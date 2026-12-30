#!/usr/bin/env python3
"""Regenerate per-candidate mutation patch records (directive §4) for the
E3b source-form executions.

For every candidate in analysis/eval_candidates.tsv whose source file exists
at the pinned tag, this script:
  1. fetches the original source file from raw.githubusercontent.com at the
     recorded pinned tag (the four tag->commit pins were re-verified against
     git ls-remote: a9b85dcf / 812d849c / faad4059; axon verified by the
     package's independent re-execution report and rate-limit-retried here),
  2. applies the EXACT form-M1 edit used by AmbSourceRunner (byte-faithful
     port of applyM1: import + private field + injector method; interfaces
     get the injector method only),
  3. writes original / mutated files, a unified diff, and SHA-256 hashes to
     external-src/analysis/phase_d2_src/patches/<system>/.

The patches document the edits that the executed runs applied in temporary
copies (the original executions did not persist them); regeneration is
deterministic from the pinned sources by the same algorithm.
"""
import csv
import difflib
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

ROOT = "/home/z/my-project/external-src"
AN = os.path.join(ROOT, "analysis")
TSV = os.path.join(AN, "eval_candidates.tsv")
PATCH_BASE = os.path.join(AN, "phase_d2_src", "patches")

SYSTEMS = {
    "keycloak": {
        "owner_repo": "keycloak/keycloak",
        "tag": "26.0.7",
        "roots": ["services", "server-spi", "server-spi-private", "core",
                  "model/storage", "model/storage-private"],
    },
    "axon-framework": {
        # NOTE: the repository moved from the AxonFramework organization to
        # AxonIQ/AxonFramework (December 2025). The recorded pin commit
        # a5ef2c04 resolves identically at the new location (re-verified via
        # git ls-remote refs/tags/axon-4.10.3^{}).
        "owner_repo": "AxonIQ/AxonFramework",
        "tag": "axon-4.10.3",
        "roots": ["messaging", "modelling", "config"],
    },
    "hibernate-orm": {
        "owner_repo": "hibernate/hibernate-orm",
        "tag": "6.4.4",
        "roots": ["hibernate-core"],
    },
    # jenkins: original/mutated files are recorded by AmbSourceRunnerJenkins;
    # this script only post-processes them into diffs (see below).
    "jenkins": {
        "owner_repo": "jenkinsci/jenkins",
        "tag": "jenkins-2.440.3",
        "roots": ["core"],
        "staged": os.path.join(ROOT, "jenkins-src"),
    },
}

CLASS_RE = re.compile(
    r'^(public\s+|final\s+|abstract\s+|sealed\s+|non-sealed\s+|strictfp\s+|@")'
    r'.*?(class|interface|enum|record)\s+' + r'{FILE}' + r'\b.*')


def apply_m1(text, file_name, tgt_fqn):
    """Byte-faithful port of AmbSourceRunner.applyM1."""
    simple = tgt_fqn[tgt_fqn.rindex('.') + 1:]
    ident = simple[simple.rindex('$') + 1:] if '$' in simple else simple
    file_simple = re.sub(r'\.java$', '', file_name)
    lines = text.split('\n')
    last_import = -1
    is_interface = False
    class_line = -1
    pat = re.compile(
        r'^(public\s+|final\s+|abstract\s+|sealed\s+|non-sealed\s+|strictfp\s+|@")'
        r'.*?(class|interface|enum|record)\s+' + re.escape(file_simple) + r'\b.*',
        re.ASCII)
    for i, line in enumerate(lines):
        t = line.strip()
        if t.startswith('import '):
            last_import = i
        if class_line < 0 and pat.fullmatch(t):
            if ' interface ' in t or t.startswith('interface '):
                is_interface = True
            class_line = i
    if class_line < 0:
        raise RuntimeError('class decl not found: ' + file_name)

    def package_line(ls):
        for i, l in enumerate(ls):
            if l.strip().startswith('package '):
                return i
        return -1

    insert_import = last_import + 1 if last_import >= 0 else package_line(lines) + 1
    lines.insert(insert_import, 'import ' + tgt_fqn + ';')
    class_idx = class_line if class_line < insert_import else class_line + 1
    decl = lines[class_idx]
    pad = decl[:min(4, len(decl) - len(decl.strip()))]
    members = []
    if not is_interface:
        members += ['', pad + '    private ' + simple + ' offending' + ident + ';',
                    pad + '    public void inject' + ident + '(' + simple
                    + ' v) { this.offending' + ident + ' = v; }']
    else:
        members += ['', pad + '    void inject' + ident + '(' + simple + ' v);']
    brace_line = class_idx
    for i in range(class_idx, min(class_idx + 8, len(lines))):
        if '{' in lines[i]:
            brace_line = i
            break
    lines[brace_line + 1:brace_line + 1] = members
    return '\n'.join(lines)


def sha256(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def fetch(url, tries=3):
    for a in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read().decode('utf-8')
        except Exception as e:
            if a == tries - 1:
                print(f"    [fail] {url}: {e}")
                return None
            time.sleep(2 + 2 * a)


def rel_java(fqn):
    top = fqn.split('$')[0]
    return top.replace('.', '/') + '.java'


def process_system(sys_name, rows):
    cfg = SYSTEMS[sys_name]
    outdir = os.path.join(PATCH_BASE, sys_name)
    os.makedirs(outdir, exist_ok=True)
    fetched = {}
    manifest = []
    for r in rows:
        mutant, src, tgt = r['mutant'], r['source'], r['target']
        rel = rel_java(src)
        orig = None
        used_root = None
        if 'staged' in cfg:  # jenkins: already staged locally
            p = os.path.join(cfg['staged'], cfg['roots'][0], 'src', 'main', 'java', rel)
            if os.path.exists(p):
                orig = open(p, encoding='utf-8').read()
                used_root = cfg['roots'][0] + ' (staged)'
        else:
            for root in cfg['roots']:
                url = (f"https://raw.githubusercontent.com/{cfg['owner_repo']}/"
                       f"{cfg['tag']}/{root}/src/main/java/{rel}")
                key = url
                if key in fetched:
                    orig, used_root, hit = fetched[key]
                    if hit:
                        break
                    continue
                t = fetch(url)
                fetched[key] = (t, root, t is not None)
                if t is not None:
                    orig, used_root = t, root
                    break
        if orig is None:
            manifest.append({'mutant': mutant, 'source': src, 'target': tgt,
                             'status': 'source-not-found-at-pin'})
            continue
        try:
            mut = apply_m1(orig, rel.rsplit('/', 1)[-1], tgt)
        except Exception as e:
            manifest.append({'mutant': mutant, 'source': src, 'target': tgt,
                             'status': f'edit-failed: {e}'})
            continue
        base = rel.rsplit('/', 1)[-1]
        diff = difflib.unified_diff(
            orig.splitlines(True), mut.splitlines(True),
            fromfile=f'original/{base}', tofile=f'mutated/{base}', n=3)
        patch = ''.join(diff)
        with open(os.path.join(outdir, mutant + '.original.java'), 'w') as f:
            f.write(orig)
        with open(os.path.join(outdir, mutant + '.mutated.java'), 'w') as f:
            f.write(mut)
        with open(os.path.join(outdir, mutant + '.patch'), 'w') as f:
            f.write(patch)
        manifest.append({
            'mutant': mutant, 'source': src, 'target': tgt,
            'source_root': used_root, 'pinned_tag': cfg['tag'],
            'original_sha256': sha256(orig), 'mutated_sha256': sha256(mut),
            'patch_sha256': sha256(patch), 'status': 'regenerated',
        })
        print(f"  [ok] {mutant} ({used_root})")
    with open(os.path.join(outdir, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1)
    ok = sum(1 for m in manifest if m['status'] == 'regenerated')
    print(f"{sys_name}: {ok} patches regenerated, "
          f"{len(manifest) - ok} not found/failed")
    return manifest


def jenkins_post_diff():
    """If AmbSourceRunnerJenkins already recorded original/mutated files,
    generate the unified diffs + manifest from them."""
    d = os.path.join(PATCH_BASE, 'jenkins')
    if not os.path.isdir(d):
        return None
    manifest = []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.hash'):
            continue
        mutant = fn[:-len('.hash')]
        o = open(os.path.join(d, mutant + '.original.java'), encoding='utf-8').read()
        m = open(os.path.join(d, mutant + '.mutated.java'), encoding='utf-8').read()
        diff = ''.join(difflib.unified_diff(
            o.splitlines(True), m.splitlines(True),
            fromfile='original/' + mutant, tofile='mutated/' + mutant, n=3))
        with open(os.path.join(d, mutant + '.patch'), 'w') as f:
            f.write(diff)
        h = open(os.path.join(d, fn)).read().strip().split('\t')
        manifest.append({'mutant': mutant, 'original_sha256': h[1],
                         'mutated_sha256': h[2], 'patch_sha256': sha256(diff),
                         'status': 'recorded-by-driver'})
    if manifest:
        with open(os.path.join(d, 'manifest_driver.json'), 'w') as f:
            json.dump(manifest, f, indent=1)
    return manifest


def main():
    only = sys.argv[1:] or list(SYSTEMS)
    rows = list(csv.DictReader(open(TSV), delimiter='\t'))
    print(f"candidates loaded: {len(rows)}")
    for sys_name in only:
        if sys_name == 'jenkins':
            continue  # handled by the driver + post-diff
        sub = [r for r in rows if r['system'] == sys_name]
        print(f"== {sys_name} ({len(sub)} candidates) ==")
        process_system(sys_name, sub)
    if 'jenkins' in only:
        m = jenkins_post_diff()
        print(f"jenkins: {len(m) if m else 0} driver-recorded patches processed")


if __name__ == '__main__':
    main()

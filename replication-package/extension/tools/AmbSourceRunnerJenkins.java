import com.tngtech.archunit.core.domain.Dependency;
import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/**
 * AMB continuation (jenkins completion): SOURCE-FORM execution of the E3b
 * designed violations for JENKINS, the system whose upstream core-module
 * build failed (exit 137, documented in the package build-attempt record).
 *
 * Protocol: identical to AmbSourceRunner (the exact form-M1 edit observed in
 * the frozen E2 corpus: import + private field + injector method; interfaces
 * get the injector method only - adapted form, documented), compiled with
 * targeted single-file compilation against the PINNED RELEASED jenkins-core
 * artifact (2.440.3, the same bytecode artifact the executed baseline used)
 * and its Maven-resolved dependency classpath, and evaluated by per-rule
 * differential attribution against that baseline.
 *
 * Declared difference from the three built systems: the jenkins core-module
 * build failed, so the compile classpath is anchored on the released
 * jenkins-core classes rather than locally built module classes; module-build
 * equivalence is therefore NOT verified for jenkins.
 *
 * Directive Sec.4 addition: for every candidate the driver records the
 * original file, the mutated file, and their SHA-256 hashes under
 * analysis/phase_d2_src/patches/jenkins/ for patch generation.
 */
public class AmbSourceRunnerJenkins {

    static final String ROOT = "/home/z/my-project/external-src";
    static final Path SRC_ROOT = Paths.get(ROOT + "/jenkins-src/core/src/main/java");
    static final Path CLASS_DIR = Paths.get(ROOT + "/extracted/jenkins-core");
    static final Path CP_FILE = Paths.get(ROOT + "/classpath_jenkins.txt");
    static final Path PATCH_DIR = Paths.get(ROOT + "/analysis/phase_d2_src/patches/jenkins");
    static final Path WORK = Paths.get(ROOT + "/analysis/phase_d2_src");

    static final String[] MODULES = {"hudson.model", "hudson.tasks",
            "hudson.security", "jenkins.model", "hudson.util"};
    static final Map<String, List<String>> FORBIDDEN = new HashMap<>();

    public static void main(String[] args) throws Exception {
        FORBIDDEN.put("hudson.tasks|hudson.model", Arrays.asList("J-D1"));

        String cp = new String(Files.readAllBytes(CP_FILE), StandardCharsets.UTF_8).trim();
        Files.createDirectories(WORK);
        Files.createDirectories(PATCH_DIR);

        JavaClasses base = new ClassFileImporter().importPaths(CLASS_DIR.toString());
        Map<String, Set<String>> baseEdges = extractEdges(base);
        System.out.println("== jenkins: baseline " + baseEdges.size()
                + " in-scope sources from " + CLASS_DIR);

        List<String> lines = Files.readAllLines(Paths.get(ROOT + "/analysis/eval_candidates.tsv"));
        StringBuilder json = new StringBuilder("{\n\"system\": \"jenkins\",\n\"form\": "
                + "\"M1 source edit (E2 corpus form); targeted single-file compilation "
                + "against the pinned released jenkins-core artifact and its resolved "
                + "dependency classpath (module build failed, exit 137; module-build "
                + "equivalence not verified for jenkins); per-rule differential "
                + "attribution\",\n\"candidates\": [\n");
        boolean first = true;
        int ok = 0, compileFail = 0, notFound = 0, edgeVerified = 0;
        for (String ln : lines.subList(1, lines.size())) {
            String[] p = ln.split("\t");
            if (!p[0].equals("jenkins")) {
                continue;
            }
            String mutant = p[1], src = p[2], tgt = p[3];
            Path file = locate(SRC_ROOT, src);
            if (file == null) {
                notFound++;
                json.append(first ? "" : ",\n").append(String.format(
                        "  {\"mutant\":\"%s\",\"status\":\"source-not-found\"}", mutant));
                first = false;
                continue;
            }
            String original = new String(Files.readAllBytes(file), StandardCharsets.UTF_8);
            String mutated;
            try {
                mutated = applyM1(original, file.getFileName().toString(), tgt);
            } catch (Exception e) {
                notFound++;
                json.append(first ? "" : ",\n").append(String.format(
                        "  {\"mutant\":\"%s\",\"status\":\"edit-failed:%s\"}",
                        mutant, e.getMessage()));
                first = false;
                continue;
            }
            // directive Sec.4: record original + mutated + hashes
            recPatch(mutant, original, mutated);

            Path tmpDir = Files.createTempDirectory("ambm1");
            Path tmpJava = tmpDir.resolve(file.getFileName().toString());
            Files.write(tmpJava, mutated.getBytes(StandardCharsets.UTF_8));
            Path outDir = Files.createTempDirectory("ambout");
            Process jv = new ProcessBuilder(
                    System.getProperty("java.home") + "/bin/javac",
                    "-nowarn", "-J-Xmx800m", "-cp", cp, "-d", outDir.toString(),
                    tmpJava.toString())
                    .redirectErrorStream(true).start();
            String jout = new String(jv.getInputStream().readAllBytes());
            int rc = jv.waitFor();
            boolean compiled = rc == 0;
            boolean newEdge = false;
            String verdict = null;
            Set<String> firedBase = new TreeSet<>();
            Set<String> firedMut = new TreeSet<>();
            if (compiled) {
                Path mutClasses = Files.createTempDirectory("ambclasses");
                copyDir(CLASS_DIR, mutClasses);
                String internal = src.replace('.', '/');
                String top = (internal.contains("$")
                        ? internal.substring(0, internal.indexOf('$')) : internal)
                        .substring(internal.lastIndexOf('/') + 1);
                String pkgDir = internal.contains("/")
                        ? internal.substring(0, internal.lastIndexOf('/') + 1) : "";
                String topInternal = (internal.contains("$")
                        ? internal.substring(0, internal.indexOf('$')) : internal);
                Files.deleteIfExists(mutClasses.resolve(topInternal + ".class"));
                Path pkgPath = mutClasses.resolve(pkgDir);
                if (Files.isDirectory(pkgPath)) {
                    try (DirectoryStream<Path> ds = Files.newDirectoryStream(pkgPath,
                            top + "*.class")) {
                        for (Path f : ds) {
                            Files.delete(f);
                        }
                    }
                }
                try (var walk = Files.walk(outDir)) {
                    for (Path f : walk.toList()) {
                        Path t = mutClasses.resolve(outDir.relativize(f).toString());
                        if (Files.isDirectory(f)) {
                            Files.createDirectories(t);
                        } else {
                            Files.createDirectories(t.getParent());
                            Files.copy(f, t, StandardCopyOption.REPLACE_EXISTING);
                        }
                    }
                }
                JavaClasses mut = new ClassFileImporter().importPaths(mutClasses.toString());
                Map<String, Set<String>> mutEdges = extractEdges(mut);
                newEdge = mutEdges.containsKey(src) && mutEdges.get(src).contains(tgt);
                boolean baseEdge = baseEdges.containsKey(src)
                        && baseEdges.get(src).contains(tgt);
                firedBase = firedRules(baseEdges, src);
                firedMut = firedRules(mutEdges, src);
                Set<String> newly = new TreeSet<>(firedMut);
                newly.removeAll(firedBase);
                verdict = !newly.isEmpty() ? "detected"
                        : (!firedBase.isEmpty() ? "masked" : "no-differential-finding");
                if (newEdge) {
                    edgeVerified++;
                }
                ok++;
                deleteDir(mutClasses);
            } else {
                compileFail++;
                verdict = "compile-failed";
            }
            deleteDir(outDir);
            deleteDir(tmpDir);
            String log = jout.replace("\"", "'").replace("\n", " ").trim();
            json.append(first ? "" : ",\n").append(String.format(
                    "  {\"mutant\":\"%s\",\"source\":\"%s\",\"target\":\"%s\","
                            + "\"compiled\":%b,\"compile_log\":\"%s\","
                            + "\"new_edge_verified\":%b,"
                            + "\"fired_base_rules\":[%s],"
                            + "\"fired_mut_rules\":[%s],\"verdict\":\"%s\"}",
                    mutant, src, tgt, compiled,
                    log.substring(0, Math.min(140, log.length())),
                    newEdge, join(firedBase), join(firedMut), verdict));
            System.out.println("  " + mutant + " -> " + verdict
                    + " (edge=" + newEdge + ")");
            first = false;
        }
        json.append("\n],\n\"summary\": {\"compiled\": ").append(ok)
                .append(", \"compile_failed\": ").append(compileFail)
                .append(", \"source_not_found\": ").append(notFound)
                .append(", \"edge_verified\": ").append(edgeVerified)
                .append("}\n}\n");
        Path out = WORK.resolve("jenkins_source_results.json");
        Files.write(out, json.toString().getBytes());
        System.out.println("written " + out + " (compiled " + ok
                + ", compile-failed " + compileFail + ", not-found " + notFound
                + ", edge-verified " + edgeVerified + ")");
    }

    // ---------- form M1 (exact E2 corpus edit; identical to AmbSourceRunner) ----------

    static String applyM1(String text, String fileName, String tgtFqn) {
        String simple = tgtFqn.substring(tgtFqn.lastIndexOf('.') + 1);
        String ident = simple.contains("$")
                ? simple.substring(simple.lastIndexOf('$') + 1) : simple;
        String fileSimple = fileName.replaceAll("\\.java$", "");
        List<String> lines = new ArrayList<>(Arrays.asList(text.split("\n", -1)));
        int lastImport = -1;
        boolean isInterface = false;
        int classLine = -1;
        for (int i = 0; i < lines.size(); i++) {
            String t = lines.get(i).trim();
            if (t.startsWith("import ")) {
                lastImport = i;
            }
            if (classLine < 0 && (t.matches("^(public\\s+|final\\s+|abstract\\s+|"
                    + "sealed\\s+|non-sealed\\s+|strictfp\\s+|@\")" + ".*"
                    + "?(class|interface|enum|record)\\s+"
                    + java.util.regex.Pattern.quote(fileSimple) + "\\b.*"))) {
                if (t.contains(" interface ") || t.startsWith("interface ")) {
                    isInterface = true;
                }
                classLine = i;
            }
        }
        if (classLine < 0) {
            throw new IllegalStateException("class decl not found: " + fileName);
        }
        int insertImport = lastImport >= 0 ? lastImport + 1 : packageLine(lines) + 1;
        lines.add(insertImport, "import " + tgtFqn + ";");
        int classIdx = classLine < insertImport ? classLine : classLine + 1;
        String declLine = lines.get(classIdx);
        String pad = declLine.substring(0,
                Math.min(4, declLine.length() - declLine.trim().length()));
        List<String> members = new ArrayList<>();
        if (!isInterface) {
            members.add("");
            members.add(pad + "    private " + simple + " offending" + ident + ";");
            members.add(pad + "    public void inject" + ident + "(" + simple
                    + " v) { this.offending" + ident + " = v; }");
        } else {
            members.add("");
            members.add(pad + "    void inject" + ident + "(" + simple + " v);");
        }
        int braceLine = classIdx;
        for (int i = classIdx; i < Math.min(classIdx + 8, lines.size()); i++) {
            if (lines.get(i).contains("{")) {
                braceLine = i;
                break;
            }
        }
        lines.addAll(braceLine + 1, members);
        return String.join("\n", lines);
    }

    static int packageLine(List<String> lines) {
        for (int i = 0; i < lines.size(); i++) {
            if (lines.get(i).trim().startsWith("package ")) {
                return i;
            }
        }
        return -1;
    }

    // ---------- patch records (directive Sec.4) ----------

    static void recPatch(String mutant, String original, String mutated) throws Exception {
        Path o = PATCH_DIR.resolve(mutant + ".original.java");
        Path m = PATCH_DIR.resolve(mutant + ".mutated.java");
        Files.write(o, original.getBytes(StandardCharsets.UTF_8));
        Files.write(m, mutated.getBytes(StandardCharsets.UTF_8));
        String rec = String.format("%s\t%s\t%s\n", mutant,
                sha256(original), sha256(mutated));
        Files.write(PATCH_DIR.resolve(mutant + ".hash"), rec.getBytes());
    }

    static String sha256(String s) throws Exception {
        byte[] h = java.security.MessageDigest.getInstance("SHA-256")
                .digest(s.getBytes(StandardCharsets.UTF_8));
        StringBuilder b = new StringBuilder();
        for (byte x : h) {
            b.append(String.format("%02x", x));
        }
        return b.toString();
    }

    // ---------- infrastructure (identical semantics to AmbSourceRunner) ----------

    static Path locate(Path root, String fqn) {
        String rel = fqn.replace('.', '/') + ".java";
        String relTop = (fqn.contains("$")
                ? fqn.substring(0, fqn.indexOf('$')) : fqn)
                .replace('.', '/') + ".java";
        for (String rr : new String[]{rel, relTop}) {
            Path p = root.resolve(rr);
            if (Files.exists(p)) {
                return p;
            }
        }
        return null;
    }

    static Map<String, Set<String>> extractEdges(JavaClasses classes) {
        Set<String> scope = new HashSet<>();
        for (JavaClass cl : classes) {
            if (moduleOf(cl.getName()) != null) {
                scope.add(cl.getName());
            }
        }
        Map<String, Set<String>> edges = new HashMap<>();
        for (String s : scope) {
            JavaClass cl = classes.get(s);
            if (cl == null) {
                continue;
            }
            for (Dependency d : cl.getDirectDependenciesFromSelf()) {
                String t = d.getTargetClass().getName();
                if (scope.contains(t)) {
                    edges.computeIfAbsent(s, k -> new HashSet<>()).add(t);
                }
            }
        }
        return edges;
    }

    static Set<String> firedRules(Map<String, Set<String>> edges, String src) {
        Set<String> on = new HashSet<>();
        Set<String> ts = edges.get(src);
        if (ts == null) {
            return on;
        }
        String sm = moduleOf(src);
        for (String t : ts) {
            String tm = moduleOf(t);
            if (tm == null || sm == null) {
                continue;
            }
            List<String> rs = FORBIDDEN.get(sm + "|" + tm);
            if (rs != null) {
                on.addAll(rs);
            }
        }
        return on;
    }

    static String moduleOf(String fqn) {
        for (String m : MODULES) {
            if (fqn.equals(m) || fqn.startsWith(m + ".")) {
                return m;
            }
        }
        return null;
    }

    static String join(Set<String> s) {
        StringBuilder b = new StringBuilder();
        for (String x : s) {
            if (b.length() > 0) {
                b.append(", ");
            }
            b.append("\"").append(x).append("\"");
        }
        return b.toString();
    }

    static void copyDir(Path from, Path to) throws IOException {
        try (var walk = Files.walk(from)) {
            for (Path f : walk.toList()) {
                Path t = to.resolve(from.relativize(f).toString());
                if (Files.isDirectory(f)) {
                    Files.createDirectories(t);
                } else {
                    Files.copy(f, t, StandardCopyOption.REPLACE_EXISTING);
                }
            }
        }
    }

    static void deleteDir(Path p) throws IOException {
        try (var walk = Files.walk(p)) {
            walk.sorted(Comparator.reverseOrder()).forEach(x -> x.toFile().delete());
        }
    }
}

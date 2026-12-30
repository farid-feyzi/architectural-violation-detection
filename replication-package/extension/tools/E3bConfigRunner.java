import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.lang.ArchRule;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import java.io.PrintWriter;
import java.nio.file.*;
import java.util.*;

/**
 * E3b configuration family (declared before execution; directive §7 analog):
 *
 *  - C0 (harness control): the tool is executed over the pinned bytecode
 *    artifacts with an EMPTY rule set - a pipeline check; zero findings by
 *    construction. EXECUTED here.
 *  - C1-generic (the frozen, project-independent name-convention rule set
 *    gen-g1..g6 of the grid): executed over the same artifacts. Also
 *    reports, per system, how many classes reside in any pattern source
 *    package (controller/service/repository/entity/domain/ui/dao/web); a
 *    pattern rule with zero matching classes cannot fire on any state of
 *    the system, including every source-form mutant (an M1 edit adds one
 *    field to an existing class and cannot introduce packages).
 *
 * Both configurations are stated at the executed-record level; C2 (the
 * operationalized constraint set) and the single-family/leave-one-out
 * configurations are covered by the delivered per-rule differential records
 * (C2 executed) and by declared derivation from them (see
 * e3b_config_family.json).
 */
public class E3bConfigRunner {

    static final String ROOT = "/home/z/my-project/external-src";

    static final String[][] SYSTEMS = {
            {"keycloak", "bytecode/keycloak-services-26.0.7.jar"},
            {"axon-framework", "bytecode/axon-messaging-4.10.3.jar"},
            {"jenkins", "bytecode/jenkins-core-2.440.3.jar"},
            {"hibernate-orm", "bytecode/hibernate-core-6.4.4.Final.jar"},
    };

    static final String[] PATTERN_PKGS = {"controller", "service", "repository",
            "entity", "domain", "ui", "dao", "web"};

    public static void main(String[] args) throws Exception {
        StringBuilder json = new StringBuilder("{\n\"family\": \"E3b configuration family "
                + "(C0 harness control; C1-generic frozen convention rules); declared before "
                + "execution\",\n\"per_system\": [\n");
        boolean first = true;
        for (String[] sys : SYSTEMS) {
            String name = sys[0];
            Path jar = Paths.get(ROOT, sys[1]);
            JavaClasses classes = new ClassFileImporter()
                    .importJar(new java.util.jar.JarFile(jar.toFile()));

            // C0: empty rule set - pipeline check (import succeeds, zero rules)
            int c0Rules = 0;
            int c0Findings = 0;

            // C1-generic: the six frozen convention rules
            List<ArchRule> g = new ArrayList<>();
            g.add(noClasses().that().resideInAPackage("..controller..")
                    .should().dependOnClassesThat().resideInAPackage("..model.."));
            g.add(noClasses().that().resideInAPackage("..service..")
                    .should().dependOnClassesThat().resideInAPackage("..controller.."));
            g.add(noClasses().that().resideInAPackage("..repository..")
                    .should().dependOnClassesThat().resideInAPackage("..controller.."));
            g.add(noClasses().that().resideInAPackage("..entity..")
                    .should().dependOnClassesThat().resideInAPackage("..service.."));
            g.add(noClasses().that().resideInAPackage("..domain..")
                    .should().dependOnClassesThat().resideInAPackage("..ui.."));
            g.add(noClasses().that().resideInAPackage("..dao..")
                    .should().dependOnClassesThat().resideInAPackage("..web.."));
            Map<String, Integer> findings = new LinkedHashMap<>();
            Map<String, Integer> vacuous = new LinkedHashMap<>();
            for (int i = 0; i < g.size(); i++) {
                int n = 0;
                try {
                    g.get(i).check(classes);
                } catch (AssertionError e) {
                    String msg = e.getMessage();
                    java.util.regex.Matcher m = java.util.regex.Pattern.compile(
                            "was violated \\((\\d+) times?\\)").matcher(msg);
                    if (m.find()) {
                        n = Integer.parseInt(m.group(1));
                    } else if (msg.contains("failed to check any classes")) {
                        vacuous.put("gen-g" + (i + 1), 1);
                    } else {
                        throw e;
                    }
                }
                findings.put("gen-g" + (i + 1), n);
            }
            int c1Total = findings.values().stream().mapToInt(Integer::intValue).sum();

            // pattern coverage census: classes in any pattern source package
            Map<String, Integer> census = new LinkedHashMap<>();
            Set<String> classesInPatterns = new TreeSet<>();
            for (JavaClass c : classes) {
                String n = c.getName();
                for (String p : PATTERN_PKGS) {
                    String pat = "." + p + ".";
                    if (n.contains(pat)) {
                        census.merge(p, 1, Integer::sum);
                        classesInPatterns.add(n);
                    }
                }
            }
            json.append(first ? "" : ",\n").append(String.format(
                    "  {\"system\": \"%s\", \"artifact\": \"%s\", \"imported_classes\": %d,"
                            + "\n   \"C0_empty_ruleset\": {\"rules\": %d, \"findings\": %d},"
                            + "\n   \"C1_generic\": {\"findings_per_rule\": %s, \"total\": %d,"
                            + " \"vacuous_rules\": %s},"
                            + "\n   \"pattern_census\": %s,"
                            + "\n   \"classes_in_pattern_packages\": %d}",
                    name, sys[1], classes.size(), c0Rules, c0Findings,
                    new TreeMap<>(findings), c1Total, new TreeMap<>(vacuous),
                    new TreeMap<>(census), classesInPatterns.size()));
            System.out.println(name + ": classes=" + classes.size()
                    + " C1-findings=" + c1Total + " patternClasses="
                    + classesInPatterns.size());
            first = false;
        }
        json.append("\n]\n}\n");
        Path out = Paths.get(ROOT, "analysis/e3b_config_c0_c1.json");
        Files.write(out, json.toString().getBytes());
        System.out.println("written " + out);
    }
}

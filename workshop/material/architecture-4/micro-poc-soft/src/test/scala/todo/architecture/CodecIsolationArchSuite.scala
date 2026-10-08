package todo.architecture

import com.tngtech.archunit.core.importer.ClassFileImporter
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses

/**
 * Soft isolation (v29.M3): application packages must not depend on org.virtuslab.yaml / scala-yaml.
 * Rule name pinned for outer tests: CodecIsolationArchSuite / noAppDependsOnYaml.
 */
class CodecIsolationArchSuite extends munit.FunSuite:
  test("noAppDependsOnYaml: todo.app must not depend on org.virtuslab.yaml"):
    val classes = ClassFileImporter().importPackages("todo")
    val rule = noClasses()
      .that()
      .resideInAPackage("todo.app..")
      .should()
      .dependOnClassesThat()
      .resideInAPackage("org.virtuslab.yaml..")
    rule.check(classes)

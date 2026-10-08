ThisBuild / scalaVersion := "3.3.4"

lazy val codec = (project in file("codec"))
  .settings(
    name := "todo-codec",
    libraryDependencies += "org.virtuslab" %% "scala-yaml" % "0.3.0"
  )

/** Deliberate violation: cli also depends on org.virtuslab::scala-yaml (must fail isolation check). */
lazy val cli = (project in file("cli"))
  .dependsOn(codec)
  .settings(
    name := "todo-cli",
    libraryDependencies += "org.virtuslab" %% "scala-yaml" % "0.3.0"
  )

lazy val root = (project in file(".")).aggregate(codec, cli)

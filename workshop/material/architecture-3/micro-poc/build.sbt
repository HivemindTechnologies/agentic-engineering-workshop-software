ThisBuild / scalaVersion := "3.3.4"
ThisBuild / organization := "hivemind"
ThisBuild / version := "0.1.0-SNAPSHOT"

lazy val sharedSettings = Seq(
  scalacOptions ++= Seq("-deprecation", "-feature", "-unchecked", "-Werror")
)

/** Owns org.virtuslab::scala-yaml. Public surface: StoreCodec / TodoDto only. */
lazy val codec = (project in file("codec"))
  .settings(
    sharedSettings,
    name := "todo-codec",
    libraryDependencies ++= Seq(
      "org.virtuslab" %% "scala-yaml" % "0.3.0"
    )
  )

/** Application module — must NOT depend on org.virtuslab::scala-yaml. */
lazy val cli = (project in file("cli"))
  .dependsOn(codec)
  .settings(
    sharedSettings,
    name := "todo-cli",
    libraryDependencies ++= Seq(
      "org.scalameta" %% "munit" % "1.0.3" % Test
    ),
    testFrameworks += new TestFramework("munit.Framework")
  )

lazy val root = (project in file("."))
  .aggregate(codec, cli)
  .settings(
    name := "todo-micro-poc",
    publish / skip := true
  )

ThisBuild / scalaVersion := "3.3.4"
ThisBuild / organization := "hivemind"
ThisBuild / version := "0.1.0-SNAPSHOT"

lazy val root = (project in file("."))
  .settings(
    name := "todo-micro-poc-soft",
    scalacOptions ++= Seq("-deprecation", "-feature", "-unchecked", "-Werror"),
    libraryDependencies ++= Seq(
      "org.virtuslab" %% "scala-yaml" % "0.3.0",
      "org.scalameta" %% "munit" % "1.0.3" % Test,
      "com.tngtech.archunit" % "archunit" % "1.3.0" % Test
    ),
    testFrameworks += new TestFramework("munit.Framework")
  )

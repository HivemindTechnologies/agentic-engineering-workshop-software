package todo.cli

import org.virtuslab.yaml.*

/** Fixture only — forbidden import for --expect-fail demos. */
object Bad:
  def boom: String = "[]".as[List[String]].toString

package todo.cli

/** Domain model — no low-level YAML library imports. */
final case class Todo(id: Int, title: String, done: Boolean)

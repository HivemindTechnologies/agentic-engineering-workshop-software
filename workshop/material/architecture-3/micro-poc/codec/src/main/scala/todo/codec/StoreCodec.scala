package todo.codec

import org.virtuslab.yaml.*

/**
 * Boundary facade (v29.M4): app/cli only sees this API.
 * Custom YamlCodec / org.virtuslab::scala-yaml types stay private to this module.
 */
trait StoreCodec:
  def encode(todos: List[TodoDto]): String
  def decode(content: String): Either[String, List[TodoDto]]

object StoreCodec:
  def yaml: StoreCodec = YamlStoreCodec

  /** Custom encode path: empty list → canonical `[]\n` (still behind the facade). */
  private object YamlStoreCodec extends StoreCodec:
    def encode(todos: List[TodoDto]): String =
      if todos.isEmpty then "[]\n"
      else
        todos
          .map { t =>
            s"- id: ${t.id}\n  title: \"${t.title}\"\n  done: ${t.done}"
          }
          .mkString("\n") + "\n"

    def decode(content: String): Either[String, List[TodoDto]] =
      content.as[List[TodoDto]].left.map(_.msg)

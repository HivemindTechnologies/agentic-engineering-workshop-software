package todo.codec

import org.virtuslab.yaml.*

trait StoreCodec:
  def encode(todos: List[TodoDto]): String
  def decode(content: String): Either[String, List[TodoDto]]

object StoreCodec:
  def yaml: StoreCodec = YamlStoreCodec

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

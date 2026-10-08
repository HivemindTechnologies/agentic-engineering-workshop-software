package todo.cli

import todo.codec.{StoreCodec, TodoDto}

object Main:
  private val codec: StoreCodec = StoreCodec.yaml

  def toDto(t: Todo): TodoDto = TodoDto(t.id, t.title, t.done)
  def fromDto(d: TodoDto): Todo = Todo(d.id, d.title, d.done)

  def encodeAll(todos: List[Todo]): String =
    codec.encode(todos.map(toDto))

  def decodeAll(raw: String): Either[String, List[Todo]] =
    codec.decode(raw).map(_.map(fromDto))

  def main(args: Array[String]): Unit =
    val sample = List(Todo(1, "demo", false))
    val yaml = encodeAll(sample)
    println(yaml)
    println(decodeAll(yaml))

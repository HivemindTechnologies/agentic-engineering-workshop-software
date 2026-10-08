package todo.app

import todo.codec.{StoreCodec, TodoDto}

object Main:
  private val codec: StoreCodec = StoreCodec.yaml

  def toDto(t: Todo): TodoDto = TodoDto(t.id, t.title, t.done)
  def fromDto(d: TodoDto): Todo = Todo(d.id, d.title, d.done)

  def encodeAll(todos: List[Todo]): String =
    codec.encode(todos.map(toDto))

  def decodeAll(raw: String): Either[String, List[Todo]] =
    codec.decode(raw).map(_.map(fromDto))

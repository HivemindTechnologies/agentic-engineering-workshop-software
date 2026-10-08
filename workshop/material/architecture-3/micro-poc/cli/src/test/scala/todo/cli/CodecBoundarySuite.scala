package todo.cli

class CodecBoundarySuite extends munit.FunSuite:
  test("round-trip through StoreCodec facade"):
    val todos = List(Todo(1, "buy milk", false), Todo(2, "ship", true))
    val encoded = Main.encodeAll(todos)
    assertEquals(Main.decodeAll(encoded), Right(todos))

  test("empty list encodes to canonical yaml"):
    assertEquals(Main.encodeAll(Nil), "[]\n")

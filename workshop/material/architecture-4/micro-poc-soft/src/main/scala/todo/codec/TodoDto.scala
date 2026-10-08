package todo.codec

import org.virtuslab.yaml.*

final case class TodoDto(id: Int, title: String, done: Boolean) derives YamlCodec

package todo.codec

import org.virtuslab.yaml.*

/** Wire DTO — stays in the codec module (may use YamlCodec). */
final case class TodoDto(id: Int, title: String, done: Boolean) derives YamlCodec

# 💡 Laws

**A law holds for every input.** An example test checks the inputs you wrote down. A property checks inputs nobody wrote down.

----

## Fitted to the examples

<img src="assets/images/xkcd-221-random-number.png" alt="getRandomNumber returns 4, chosen by fair dice roll, guaranteed to be random" class="comic">

<p class="credit">xkcd 221 "Random Number" · CC BY-NC 2.5 · xkcd.com/221</p>

- An example test checks a few fixed inputs, for example one todo due yesterday
- Code can be right for exactly those inputs and wrong for all others, like the comic
- A property test draws new random inputs on every run, so code fitted to a few inputs is likely to fail

----

## Four laws of overdue

- **Subset:** every result is one of the open todos it got
- **Boundary:** a todo due `today` is never in the result; it pins the second wrong case
- **Monotone:** a todo overdue `today` is still overdue the day after
- **Idempotent:** `overdue` applied to its own result changes nothing

----

## Monotone as a property

```scala
property("a todo overdue today is overdue tomorrow") {
  forAll(genDate) { today =>  // any date
    forAll(genTodosNear(today)) { open =>
      val now  = overdue(open, today).toSet
      val next = overdue(open, today.plusDays(1)).toSet
      now.subsetOf(next)
    }
  }
}
```

Written against the proposed `overdue(open, today)` from Types. `munit-scalacheck` is already in `build.sbt`.
Against `LocalDate.now()` this law cannot be tested reliably.

----

## Review the generator first

The generator decides what the law is worth:

```scala
val title = Title("Pay rent").toOption.get  // any valid title

def genTodosNear(today: LocalDate): Gen[List[Todo.Open]] =
  Gen.listOf(
    for
      id     <- Gen.posNum[Int]
      offset <- Gen.choose(-3, 3)  // days from today
      hasDue <- Gen.frequency(9 -> true, 1 -> false)  // 1 in 10: no date
      due     = Option.when(hasDue)(DueDate(today.plusDays(offset)))
    yield Todo.Open(TodoId(id), title, due)
  )
```

- Offsets of -3 to 3: about one dated todo in seven is due `today`
- Dates from any year: almost none is due `today`, so the boundary law checks nothing

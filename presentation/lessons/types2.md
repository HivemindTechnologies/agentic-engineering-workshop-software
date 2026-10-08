# 💡 Types

**Let the compiler hold the rule.** A rule in a review comment is a suggestion to the agent. A rule in a type is enforced: the build fails, or the value cannot be constructed.

----

## Plausible code

<img src="assets/images/xkcd-1513-code-quality.png" alt="code described as being written by someone who has never seen code but has heard it described" class="comic">

<p class="credit">xkcd 1513 “Code Quality” · CC BY-NC 2.5 · xkcd.com/1513</p>

**It compiles and reads well. Which case is wrong?**

----

## One rule, three wrong cases

`todo list --overdue`: the open todos whose due date lies before today.

| Plausible code lists | Pinned by |
| --- | --- |
| a done todo | a type (Types) |
| a todo due today | a law (Laws) |
| a todo without a due date | a test per criterion (Review, earlier today) |

----

## Types

<img src="assets/images/xkcd-1537-types.png" alt="a weakly typed language cheerfully returning nonsense for every operation" class="comic">

<p class="credit">xkcd 1537 "Types" · CC BY-NC 2.5 · xkcd.com/1537 · split into three columns</p>

**Which rule in your code could a type hold?**

----

## Promote a rule into a type

- **"An email is not any string":** the opaque type `Email`
- **"Low, medium or high":** the enum `Priority`
- **"Never blank":** the smart constructor `Title(raw)`, which returns an `Either`

All three exist in `todo/core`.

----

## Proposal: the overdue rule, in a type

```scala
enum Todo:
  case Open(id: TodoId, title: Title, due: Option[DueDate])
  case Done(id: TodoId, title: Title)

def overdue(open: List[Todo.Open], today: LocalDate): List[Todo.Open]
```

- **No done todos:** `overdue` takes only `Todo.Open`, so passing a done todo fails to compile
- **Fixed date:** `today` is a parameter, so a test passes in the date instead of reading the clock

# Query language

`parse()` converts a query written as a string into a matcher. Pass that matcher
to `Statistics.matches()` to select the players that satisfy the query.

```python
from parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")
for player in stats.matches(matcher):
    print(player)
```

The parser is in `src/parser.py`. It uses the existing `QueryBuilder` and
matcher classes; it does not define a separate set of matchers.

## Syntax

Queries are composed of conditions, logical operators, and optional
parentheses. Keywords are case-insensitive (`AND`, `or`, and `Not` are all
recognized). Spaces may be used between tokens.

### Conditions

| Condition | Meaning | Example |
| --- | --- | --- |
| `team = TEAM` | Player belongs to the named team | `team = NYR` |
| `field >= INTEGER` | Player's numeric field is at least the integer | `goals >= 10` |
| `field < INTEGER` | Player's numeric field is less than the integer | `assists < 20` |

The team field is named `team` and supports `=`. Numeric conditions can refer
to player attributes such as `goals`, `assists`, or the computed `points`
property. Numeric values are integers and may be negative. Attribute names are
resolved on the player when the matcher is evaluated.

Only the operators shown above are currently supported. For example, `goals >
10`, `goals = 10`, and `team >= NYR` are invalid conditions.

### Logical operators and precedence

| Operator | Meaning | Precedence |
| --- | --- | --- |
| `not` | Negates the following condition or parenthesized expression | Highest |
| `and` | Both sides must match | Middle |
| `or` | Either side must match | Lowest |

Operators of the same kind are evaluated from left to right. Parentheses can
make grouping explicit or override the default precedence:

```text
team = NYR and goals >= 10
not team = BOS
goals >= 10 and team = NYR or assists >= 5
(team = NYR or team = BOS) and goals >= 10
not (team = NYR and goals < 10)
```

The third example is interpreted as:

```text
(goals >= 10 and team = NYR) or assists >= 5
```

The grammar, expressed in EBNF, is:

```text
query       = or_expression ;
or_expression
            = and_expression, { "or", and_expression } ;
and_expression
            = not_expression, { "and", not_expression } ;
not_expression
            = "not", not_expression | primary ;
primary     = condition | "(", or_expression, ")" ;
condition   = "team", "=", identifier
            | identifier, (">=" | "<"), integer ;
```

`not` can be repeated, for example `not not team = NYR`, and applies to the
next primary expression. A primary may be a single condition or a complete
parenthesized query.

## Parser implementation

The parser proceeds in small stages:

1. `_tokenize()` recognizes identifiers, signed integer literals, comparison
   operators, parentheses, whitespace, and the logical keywords.
2. `_Parser` uses recursive-descent methods corresponding to the precedence
   levels: `_parse_or()`, `_parse_and()`, `_parse_not()`, and
   `_parse_primary()`.
3. Each condition is translated into the matching `QueryBuilder` operation:
   `plays_in()`, `has_at_least()`, or `has_fewer_than()`.
4. AND and OR groups are assembled with `QueryBuilder.and_with()` and
   `QueryBuilder.one_of()`. NOT wraps the resulting matcher with the existing
   `Not` matcher.
5. `parse()` returns the built matcher. `Statistics.matches()` calls its
   `.test(player)` method for each player and returns those that match.

```mermaid
flowchart LR
    A[Query string] --> B[_tokenize]
    B --> C[Recursive-descent parser]
    C --> D[QueryBuilder]
    C --> E[Existing Not matcher]
    D --> F[Matcher tree]
    E --> F
    F --> G[Statistics.matches]
    G --> H[Matching players]
```

The precedence parser produces matcher trees that follow the query grouping.
For example, `goals >= 10 and team = NYR or assists >= 5` becomes:

```mermaid
flowchart TD
    OR[Or]
    AND[And]
    GOALS[HasAtLeast: goals 10]
    TEAM[PlaysIn: NYR]
    ASSISTS[HasAtLeast: assists 5]
    OR --> AND
    AND --> GOALS
    AND --> TEAM
    OR --> ASSISTS
```

## Errors

`parse()` raises `TypeError` when its input is not a string. It raises
`ValueError` for empty or malformed queries, unsupported conditions, invalid
characters, or unbalanced parentheses. Examples of invalid input include:

```text
team =
goals > 10
team = NYR and
(team = NYR
```

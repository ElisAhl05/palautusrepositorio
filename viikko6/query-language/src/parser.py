import re

from matchers import Not
from query_builder import QueryBuilder


_TOKEN_PATTERN = re.compile(
    r"(?P<space>\s+)"
    r"|(?P<operator>>=|<|=)"
    r"|(?P<left_paren>\()"
    r"|(?P<right_paren>\))"
    r"|(?P<number>-?\d+)"
    r"|(?P<identifier>[A-Za-z_][A-Za-z0-9_]*)"
)


def _tokenize(expression):
    tokens = []
    position = 0

    while position < len(expression):
        match = _TOKEN_PATTERN.match(expression, position)
        if match is None:
            raise ValueError(f"Unexpected character at position {position}")

        position = match.end()
        token_type = match.lastgroup
        if token_type == "space":
            continue

        value = match.group()
        if token_type == "identifier" and value.lower() in {"and", "or", "not"}:
            token_type = value.lower()

        tokens.append((token_type, value))

    return tokens


class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._position = 0

    def parse(self):
        if not self._tokens:
            raise ValueError("Query cannot be empty")

        matcher = self._parse_or()
        if self._position != len(self._tokens):
            raise ValueError(f"Unexpected token: {self._current()[1]}")

        return matcher

    def _parse_or(self):
        matchers = [self._parse_and()]
        while self._accept("or"):
            matchers.append(self._parse_and())

        if len(matchers) == 1:
            return matchers[0]

        builders = [QueryBuilder().and_with(matcher) for matcher in matchers]
        return QueryBuilder().one_of(*builders).build()

    def _parse_and(self):
        matcher = self._parse_not()
        while self._accept("and"):
            right = self._parse_not()
            matcher = QueryBuilder().and_with(matcher).and_with(right).build()

        return matcher

    def _parse_not(self):
        if self._accept("not"):
            return Not(self._parse_not())
        return self._parse_primary()

    def _parse_primary(self):
        if self._accept("left_paren"):
            matcher = self._parse_or()
            self._expect("right_paren")
            return matcher

        field = self._expect("identifier")[1]
        operator = self._expect("operator")[1]
        value_type, value = self._expect_one_of("identifier", "number")

        builder = QueryBuilder()
        if field == "team" and operator == "=":
            return builder.plays_in(value).build()

        if field != "team" and value_type == "number":
            numeric_value = int(value)
            if operator == ">=":
                return builder.has_at_least(numeric_value, field).build()
            if operator == "<":
                return builder.has_fewer_than(numeric_value, field).build()

        raise ValueError(f"Unsupported condition: {field} {operator} {value}")

    def _current(self):
        if self._position >= len(self._tokens):
            return ("end", "end of query")
        return self._tokens[self._position]

    def _accept(self, token_type):
        if self._current()[0] != token_type:
            return False
        self._position += 1
        return True

    def _expect(self, token_type):
        token = self._current()
        if token[0] != token_type:
            raise ValueError(f"Expected {token_type}, got {token[1]}")
        self._position += 1
        return token

    def _expect_one_of(self, *token_types):
        token = self._current()
        if token[0] not in token_types:
            expected = " or ".join(token_types)
            raise ValueError(f"Expected {expected}, got {token[1]}")
        self._position += 1
        return token


def parse(expression):
    """Parse a query expression and return its matcher."""
    if not isinstance(expression, str):
        raise TypeError("Query expression must be a string")
    return _Parser(_tokenize(expression)).parse()

from matchers import *

class QueryBuilder:
    def __init__(self, matcher=All, *args):
        self._matcher = matcher(*args)

    def plays_in(self, team):
        return QueryBuilder(And, self._matcher, PlaysIn(team))

    def has_at_least(self, value, field):
        return QueryBuilder(And, self._matcher, HasAtLeast(value, field))

    def has_fewer_than(self, value, field):
        return QueryBuilder(And, self._matcher, HasFewerThan(value, field))

    def and_with(self, matcher):
        return QueryBuilder(And, self._matcher, matcher)

    def one_of(self, *args):
        return QueryBuilder(Or, *[builder.build() for builder in args])

    def build(self):
        return self._matcher

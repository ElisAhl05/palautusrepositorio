import unittest
from types import SimpleNamespace

from parser import _tokenize, parse
from player import Player
from statistics import Statistics


class TokenizerTests(unittest.TestCase):
    def test_tokenizes_example_conditions(self):
        self.assertEqual(
            _tokenize("team = NYR and goals >= 10 and goals < 20"),
            [
                ("identifier", "team"),
                ("operator", "="),
                ("identifier", "NYR"),
                ("and", "and"),
                ("identifier", "goals"),
                ("operator", ">="),
                ("number", "10"),
                ("and", "and"),
                ("identifier", "goals"),
                ("operator", "<"),
                ("number", "20"),
            ],
        )

    def test_tokenizes_parentheses_and_not_case_insensitively(self):
        self.assertEqual(
            _tokenize("NOT (goals >= -2 OR team = nyr)"),
            [
                ("not", "NOT"),
                ("left_paren", "("),
                ("identifier", "goals"),
                ("operator", ">="),
                ("number", "-2"),
                ("or", "OR"),
                ("identifier", "team"),
                ("operator", "="),
                ("identifier", "nyr"),
                ("right_paren", ")"),
            ],
        )

    def test_rejects_unrecognized_characters(self):
        with self.assertRaises(ValueError):
            _tokenize("goals @ 2")


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.nyr_scorer = Player("NYR scorer", "NYR", 12, 3)
        self.nyr_low_scorer = Player("NYR low", "NYR", 5, 1)
        self.other_scorer = Player("Other scorer", "BOS", 15, 7)
        self.other_low_scorer = Player("Other low", "BOS", 5, 1)

    def test_parses_example_and_conditions(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertTrue(matcher.test(self.nyr_scorer))
        self.assertFalse(matcher.test(self.nyr_low_scorer))
        self.assertFalse(matcher.test(self.other_scorer))

    def test_parsed_matcher_works_with_statistics_matches(self):
        stats = Statistics(
            SimpleNamespace(
                get_players=lambda: [
                    self.nyr_scorer,
                    self.nyr_low_scorer,
                    self.other_scorer,
                ]
            )
        )

        matched_players = stats.matches(
            parse("team = NYR and goals >= 10 and goals < 20")
        )

        self.assertEqual(matched_players, [self.nyr_scorer])

    def test_or_has_lower_precedence_than_and(self):
        matcher = parse("goals >= 10 and team = NYR or assists >= 5")

        self.assertTrue(matcher.test(self.nyr_scorer))
        self.assertTrue(matcher.test(self.other_scorer))
        self.assertFalse(matcher.test(self.nyr_low_scorer))

    def test_parentheses_override_precedence(self):
        matcher = parse("goals >= 10 and (team = NYR or assists >= 5)")

        self.assertTrue(matcher.test(self.nyr_scorer))
        self.assertTrue(matcher.test(self.other_scorer))
        self.assertFalse(matcher.test(self.nyr_low_scorer))

    def test_not_negates_a_condition_and_a_group(self):
        condition_matcher = parse("not team = NYR")
        group_matcher = parse("not (team = NYR or goals >= 10)")

        self.assertFalse(condition_matcher.test(self.nyr_scorer))
        self.assertTrue(condition_matcher.test(self.other_scorer))
        self.assertFalse(group_matcher.test(self.nyr_scorer))
        self.assertFalse(group_matcher.test(self.other_scorer))
        self.assertTrue(group_matcher.test(self.other_low_scorer))

    def test_not_has_higher_precedence_than_and(self):
        matcher = parse("not goals >= 10 and team = NYR")

        self.assertFalse(matcher.test(self.nyr_scorer))
        self.assertTrue(matcher.test(self.nyr_low_scorer))
        self.assertFalse(matcher.test(self.other_scorer))

    def test_invalid_queries_raise_value_error(self):
        for query in (
            "",
            "team =",
            "team = NYR and",
            "(team = NYR",
            "team = NYR)",
            "goals > 10",
            "name = Alice",
        ):
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)

    def test_non_string_query_raises_type_error(self):
        with self.assertRaises(TypeError):
            parse(None)


if __name__ == "__main__":
    unittest.main()

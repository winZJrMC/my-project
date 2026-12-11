"""Unit tests for pure helper utilities in hanny.utils."""

from __future__ import annotations

import random
import unittest

from hanny.utils import (
    format_poll_lines,
    parse_and_roll_dice,
    parse_poll_options,
    parse_separated_items,
)


class DiceRollTests(unittest.TestCase):
    def test_roll_deterministic(self) -> None:
        rng = random.Random(42)
        result = parse_and_roll_dice("3d6", rng=rng)
        self.assertEqual(result.count, 3)
        self.assertEqual(result.sides, 6)
        self.assertEqual(len(result.rolls), 3)
        self.assertEqual(result.total, sum(result.rolls))
        self.assertTrue(all(1 <= r <= 6 for r in result.rolls))

    def test_roll_implied_single_die(self) -> None:
        result = parse_and_roll_dice("d20", rng=random.Random(1))
        self.assertEqual(result.count, 1)
        self.assertEqual(result.sides, 20)

    def test_invalid_dice_expressions(self) -> None:
        for invalid in ("", "abc", "0d6", "21d6", "1d1", "1d1001", "2d-6"):
            with self.assertRaises(ValueError):
                parse_and_roll_dice(invalid)


class PollAndChoiceTests(unittest.TestCase):
    def test_parse_separated_items_trims_and_skips_empty(self) -> None:
        items = parse_separated_items(" Phở , Bún bò , , Cơm tấm ")
        self.assertEqual(items, ["Phở", "Bún bò", "Cơm tấm"])

    def test_parse_poll_options_supports_comma_and_pipe(self) -> None:
        self.assertEqual(parse_poll_options("Có, Không"), ["Có", "Không"])
        self.assertEqual(parse_poll_options("A | B | C"), ["A", "B", "C"])

    def test_parse_poll_options_enforces_bounds(self) -> None:
        with self.assertRaises(ValueError):
            parse_poll_options("Chỉ một")
        too_many = ", ".join(f"Opt {i}" for i in range(11))
        with self.assertRaises(ValueError):
            parse_poll_options(too_many)

    def test_format_poll_lines(self) -> None:
        formatted = format_poll_lines(["Trà sữa", "Cà phê"])
        self.assertEqual(formatted, "1️⃣ Trà sữa\n2️⃣ Cà phê")


if __name__ == "__main__":
    unittest.main()

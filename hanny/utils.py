"""Pure utility helpers shared across plugins."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Mapping

_DICE_PATTERN = re.compile(r"^\s*(\d*)[dD](\d+)\s*$")

MAX_DICE_COUNT = 20
MIN_DICE_SIDES = 2
MAX_DICE_SIDES = 1000
MAX_POLL_OPTIONS = 10

POLL_NUMBER_EMOJIS = (
    "1️⃣",
    "2️⃣",
    "3️⃣",
    "4️⃣",
    "5️⃣",
    "6️⃣",
    "7️⃣",
    "8️⃣",
    "9️⃣",
    "🔟",
)


@dataclass(frozen=True)
class DiceRollResult:
    """Outcome of rolling one or more dice."""

    count: int
    sides: int
    rolls: tuple[int, ...]

    @property
    def total(self) -> int:
        return sum(self.rolls)


def parse_and_roll_dice(
    expression: str,
    rng: random.Random | None = None,
) -> DiceRollResult:
    """Parse a dice expression such as ``2d6`` or ``d20`` and roll the dice.

    Raises:
        ValueError: If the format or bounds are invalid.
    """
    match = _DICE_PATTERN.match(expression)
    if not match:
        raise ValueError("Định dạng xúc xắc không hợp lệ. Ví dụ hợp lệ: `1d6`, `2d20`, `d12`.")

    raw_count, raw_sides = match.groups()
    count = int(raw_count) if raw_count else 1
    sides = int(raw_sides)

    if not 1 <= count <= MAX_DICE_COUNT:
        raise ValueError(f"Số lượng xúc xắc phải từ 1 đến {MAX_DICE_COUNT}.")
    if not MIN_DICE_SIDES <= sides <= MAX_DICE_SIDES:
        raise ValueError(
            f"Số mặt xúc xắc phải từ {MIN_DICE_SIDES} đến {MAX_DICE_SIDES}."
        )

    generator = rng or random
    rolls = tuple(generator.randint(1, sides) for _ in range(count))
    return DiceRollResult(count=count, sides=sides, rolls=rolls)


def parse_separated_items(raw_text: str, separator: str = ",") -> list[str]:
    """Split user-provided options by separator, trimming whitespace and empty items."""
    items = [item.strip() for item in raw_text.split(separator)]
    return [item for item in items if item]


def parse_poll_options(raw_options: str) -> list[str]:
    """Validate and return 2..10 poll options from a comma- or pipe-separated string."""
    separator = "|" if "|" in raw_options else ","
    options = parse_separated_items(raw_options, separator=separator)
    if len(options) < 2:
        raise ValueError("Bình chọn cần ít nhất 2 lựa chọn (phân tách bằng dấu `,` hoặc `|`).")
    if len(options) > MAX_POLL_OPTIONS:
        raise ValueError(f"Bình chọn hỗ trợ tối đa {MAX_POLL_OPTIONS} lựa chọn.")
    return options


def format_poll_results(
    options: list[str],
    votes_by_user: Mapping[int, int] | None = None,
) -> str:
    """Format poll options with live vote counts and percentage bars."""
    counts = [0] * len(options)
    if votes_by_user:
        for choice_idx in votes_by_user.values():
            if 0 <= choice_idx < len(options):
                counts[choice_idx] += 1

    total_votes = sum(counts)
    lines: list[str] = []
    for idx, option in enumerate(options):
        count = counts[idx]
        percent = round((count / total_votes) * 100) if total_votes else 0
        filled = round((count / total_votes) * 10) if total_votes else 0
        bar = "█" * filled + "░" * (10 - filled)
        lines.append(
            f"{POLL_NUMBER_EMOJIS[idx]} **{option}**\n`{bar}` **{count}** phiếu ({percent}%)"
        )
    return "\n".join(lines)

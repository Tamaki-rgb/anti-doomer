"""
Общие для всех локалей хелперы отображения уровня/титула по репутации.

Числовые пороги (кто на каком уровне, при какой репутации какой тир) — в
`app/domain/balance.py`, ОДИН раз для всех языков. Здесь — только перевод
номера уровня/индекса тира в локализованную строку; каждый файл локали
(ru.py/en.py/...) хранит свой список названий и дергает эти функции.
"""
from __future__ import annotations

import random

from app.domain import balance


def get_level_name(level_names: dict[int, str], level: int) -> str:
    return level_names.get(level, level_names[balance.MAX_LEVEL])


def get_title(reputation_title_names: list[str], reputation: int) -> str:
    index = balance.reputation_tier_index(reputation)
    return reputation_title_names[index]


def random_commitment_quote(quotes: list[str]) -> str:
    """Случайная цитата из COMMITMENT_YES_QUOTES/COMMITMENT_NO_QUOTES конкретной локали."""
    return random.choice(quotes)

"""
Движок эффектов (бонусов от снаряжения/питомцев/сезонных наград).

Сейчас в игре нет предметов с реальными эффектами — только титулы и карточки
(чисто косметические, не влияющие на числа). Но начисление наград уже
проходит через `apply_reward_modifiers()` из этого модуля, поэтому когда
появится снаряжение/питомцы с бонусами — не придётся трогать
`quest_service`/`rewards_service`, будет достаточно:
  1) начать заполнять поле `effects` в ItemCatalog реальными данными,
     например {"xp_mult": 1.10, "reputation_flat": 5},
  2) при необходимости — добавить новый ключ эффекта в EFFECT_HANDLERS ниже.

Модификаторы считаются от предметов пользователя с `is_equipped=True`
(экипированное снаряжение/активный питомец) — не путать с `is_active`
у титулов/карточек, которая отвечает только за то, что показывается в профиле.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RewardModifiers:
    """Итоговые модификаторы, применяемые к базовой награде за квест."""

    xp_mult: float = 1.0
    reputation_mult: float = 1.0
    xp_flat: int = 0
    reputation_flat: int = 0

    def apply(self, base_reputation: int, base_xp: int) -> tuple[int, int]:
        reputation = round(base_reputation * self.reputation_mult) + self.reputation_flat
        xp = round(base_xp * self.xp_mult) + self.xp_flat
        return max(reputation, 0), max(xp, 0)


# Каждый ключ эффекта в ItemCatalog.effects соответствует функции,
# которая аккумулирует его в RewardModifiers. Схема "функция на ключ"
# позволяет добавлять новые типы эффектов, не трогая места вызова.
def _apply_xp_mult(mods: dict, value) -> None:
    mods["xp_mult"] *= float(value)


def _apply_reputation_mult(mods: dict, value) -> None:
    mods["reputation_mult"] *= float(value)


def _apply_xp_flat(mods: dict, value) -> None:
    mods["xp_flat"] += int(value)


def _apply_reputation_flat(mods: dict, value) -> None:
    mods["reputation_flat"] += int(value)


EFFECT_HANDLERS = {
    "xp_mult": _apply_xp_mult,
    "reputation_mult": _apply_reputation_mult,
    "xp_flat": _apply_xp_flat,
    "reputation_flat": _apply_reputation_flat,
}


def compute_reward_modifiers(equipped_item_effects: list[dict]) -> RewardModifiers:
    """
    Принимает список `effects`-словарей экипированных предметов пользователя
    (сейчас этот список всегда пустой — экипируемых предметов ещё нет в игре)
    и возвращает суммарный модификатор.

    Неизвестные ключи эффектов молча игнорируются (не роняют начисление
    награды), но логируются вызывающей стороной при желании — это осознанное
    решение: баг в конфиге одного предмета не должен ломать всю систему наград.
    """
    acc = {"xp_mult": 1.0, "reputation_mult": 1.0, "xp_flat": 0, "reputation_flat": 0}
    for effects in equipped_item_effects:
        for key, value in (effects or {}).items():
            handler = EFFECT_HANDLERS.get(key)
            if handler:
                handler(acc, value)
    return RewardModifiers(**acc)


def apply_reward_modifiers(
    base_reputation: int, base_xp: int, equipped_item_effects: list[dict] | None = None,
) -> tuple[int, int]:
    """
    Единая точка входа: базовая награда -> итоговая награда с учётом бонусов.
    При отсутствии экипированных предметов (текущее состояние игры) возвращает
    (base_reputation, base_xp) без изменений — поведение идентично оригиналу.
    """
    modifiers = compute_reward_modifiers(equipped_item_effects or [])
    return modifiers.apply(base_reputation, base_xp)

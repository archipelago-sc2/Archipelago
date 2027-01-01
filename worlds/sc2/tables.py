from enum import IntFlag
from .item import item_names


class HeroOptions:
    KERRIGAN = "Kerrigan"
    NOVA = "Nova"
    ARTANIS = "Artanis"

    ALL_HERO_OPTIONS = (
        KERRIGAN,
        NOVA,
        ARTANIS,
    )


class HeroFlag(IntFlag):
    """Hero presence bitflag. Must match the SC2Data implementation."""
    NONE = 0
    KERRIGAN = 1
    NOVA = 2
    ARTANIS = 4


class StabilityOptions:
    STARTER_LOCATIONS = "Starter locations"
    ITEM_RE_INCLUSION = "Item re-inclusions"

    ALL_KEYS = (
        STARTER_LOCATIONS,
        ITEM_RE_INCLUSION,
    )

ENEMY_BUFF_MUTATORS = "Enemy Buff Mutators"

mutators = {
    item_names.MUTATOR_GHOST_SPAWN: 5,
    item_names.MUTATOR_VOID_DUPLICATE: 5,
    item_names.MUTATOR_NYDUS_NETWORK: 5,
    ENEMY_BUFF_MUTATORS: len(item_names.ENEMY_BUFF_MUTATOR_ITEMS),
}
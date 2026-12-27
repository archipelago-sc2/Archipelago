from __future__ import annotations
from typing import Callable, TYPE_CHECKING, TypedDict, Any
from dataclasses import dataclass, field
from collections import Counter

from ..mission_tables import SC2Mission
from ..item.item_tables import item_table, ITEM_ID_TO_NAME
from BaseClasses import CollectionState

if TYPE_CHECKING:
    from .nodes import SC2MOGenMission
    from ..apclient.client_settings import ClientSettings


def always_true(state: CollectionState) -> bool:
    """Helper method to avoid creating trivial lambdas"""
    return True


class EntryRule:
    def __init__(
        self,
        missions: list[SC2MOGenMission] | None = None,
        items: dict[str, int] | None = None,
        subrules: list['EntryRule'] | None = None,
        amount: int = -1
    ) -> None:
        self._always_fulfilled: bool | None = None
        self._depth = -1
        self.missions = missions if missions is not None else []
        self.items = items if items is not None else {}
        self.subrules = subrules if subrules is not None else []
        self.amount = amount
        self.min_depth = 0

    def resolve_amount(self) -> int:
        """Cap amount based on sub-requirements; -1 means all, -2 means all but one, etc"""
        max_amount = len(self.missions) + len(self.items) + len(self.subrules)
        if self.amount >= 0:
            if self.amount > max_amount:
                return max_amount
            return self.amount
        resolved_amount = max_amount + self.amount + 1
        if resolved_amount < 0:
            return 0
        return resolved_amount

    def is_always_fulfilled(self, in_region_creation: bool = False) -> bool:
        if self._always_fulfilled is not None:
            return self._always_fulfilled
        target_amount = self.resolve_amount()
        if target_amount == 0:
            self._always_fulfilled = True
            return self._always_fulfilled
        if len([subrule for subrule in self.subrules if subrule.is_always_fulfilled()]) >= target_amount:
            self._always_fulfilled = True
            return self._always_fulfilled
        self._always_fulfilled = False
        return self._always_fulfilled

    def is_fulfilled(self, beaten_missions: set[SC2MOGenMission], in_region_creation: bool) -> bool:
        target = self.resolve_amount()
        satisfied = 0
        if in_region_creation:
            # Region creation should assume items can be placed,
            # but later uses (eg. starter missions) should respect that this locks a mission
            satisfied += len(self.items)
        if self.missions:
            satisfied += len(beaten_missions.intersection(self.missions))
        for subrule in self.subrules:
            if subrule.is_fulfilled(beaten_missions, in_region_creation):
                satisfied += 1
                if satisfied >= target:
                    return True
        return satisfied >= target

    def _get_depth(self, beaten_missions: set[SC2MOGenMission]) -> int:
        if not self.is_fulfilled(beaten_missions, in_region_creation=True):
            return -1
        if self.is_always_fulfilled():
            return self.min_depth

        dependent_depths: list[tuple[int, str]] = []
        target_amount = self.resolve_amount()

        # Mission
        dependent_depths.extend(
            (mission.min_depth + 1, 'mission')
            for mission in beaten_missions.intersection(self.missions)
            if mission.min_depth >= 0
        )

        # Subrule
        for subrule in self.subrules:
            subrule_depth = subrule.get_depth(beaten_missions)
            if subrule_depth >= 0:
                dependent_depths.append((subrule_depth, 'subrule'))

        # Item
        if self.items:
            dependent_depths.extend([(1, 'item')] * len(self.items))

        dependent_depths.sort(key=lambda x: x[0])
        satisfied = dependent_depths[:target_amount]
        min_depth = len([x for x in satisfied if x[1] == 'mission'])
        min_depth = min_depth or 1
        if min_depth < self.min_depth:
            min_depth = self.min_depth
        return max(satisfied[-1][0], min_depth)

    def get_depth(self, beaten_missions: set[SC2MOGenMission]) -> int:
        """
        Used during generation to get the earliest depth that a mission can be entered at.
        Depth 0 means the mission is available on startup.
        Depths need not be continuous; if a mission requires two depth-0 missions, it will be depth 2.
        """
        if self._depth >= 0:
            return self._depth
        self._depth = self._get_depth(beaten_missions)
        return self._depth

    def to_lambda(self, player: int) -> Callable[[CollectionState], bool]:
        """Passed to Archipelago for use during item placement."""
        target_amount = self.resolve_amount()
        if target_amount == 0:
            return always_true

        # Missions
        item_counts = {mission.beat_item(): 1 for mission in self.missions}
        # Items
        item_counts.update(self.items)
        # Subrules
        subrules = [rule.to_lambda(player) for rule in self.subrules]

        if not subrules:
            if target_amount == len(item_counts):
                def all_items_entry_rule(state: CollectionState) -> bool:
                    return state.has_all_counts(item_counts, player)
                return all_items_entry_rule
            else:
                def item_count_entry_rule(state: CollectionState) -> bool:
                    count = 0
                    for item_name, item_count in item_counts.items():
                        if state.has(item_name, player, item_count):
                            count += 1
                            if count >= target_amount:
                                return True
                    return False
                return item_count_entry_rule
        elif not item_counts:
            if len(subrules) == 1:
                return subrules[0]
            def count_rules(state: CollectionState) -> bool:
                count = 0
                for subrule in subrules:
                    if subrule(state):
                        count += 1
                        if count >= target_amount:
                            return True
                return False

            return count_rules

        def count_rules_and_items(state: CollectionState) -> bool:
            count = 0
            for item_name, item_amount in item_counts.items():
                if state.has(item_name, player, count=item_amount):
                    count += 1
                    if count >= target_amount:
                        return True
            for subrule in subrules:
                if subrule(state):
                    count += 1
                    if count >= target_amount:
                        return True
            return False

        return count_rules_and_items

    def is_any_rule(self) -> bool:
        return self.resolve_amount() == 1

    def is_all_rule(self) -> bool:
        return self.resolve_amount() == len(self.missions) + len(self.subrules) + len(self.items)

    def simplify(self) -> EntryRule:
        result = EntryRule(
            missions=self.missions.copy(),
            items=self.items.copy(),
            subrules=[subrule.simplify() for subrule in self.subrules],
            amount=self.resolve_amount(),
        )
        # Eliminate trivial nesting of singleton subrules
        if not (result.items or result.missions) and len(result.subrules) == 1:
            return result.subrules[0]
        # and(and()) = and()
        if result.is_all_rule():
            # Remove duplicated mission IDs
            result.missions = sorted(set(result.missions), key=lambda x: x.id)
            subrules = {index: subrule for index, subrule in enumerate(result.subrules)}
            subrule_addition_index = len(subrules)
            for subrule_index, subrule in enumerate(result.subrules):
                if subrule.is_all_rule():
                    existing_missions = set(result.missions)
                    for mission in subrule.missions:
                        if mission not in existing_missions:
                            result.missions.append(mission)
                    for new_subrule in subrule.subrules:
                        assert subrule_addition_index not in subrules
                        subrules[subrule_addition_index] = new_subrule
                        subrule_addition_index += 1
                    for item_name, item_count in subrule.items.items():
                        result.items[item_name] = max(result.items.get(item_name, 0), item_count)
                    del subrules[subrule_index]
            result.subrules = list(subrules.values())
            result.amount = len(result.missions) + len(result.subrules) + len(result.items)
        # or(or()) = or()
        if result.is_any_rule():
            assert result.amount == 1
            # Remove duplicated mission IDs
            result.missions = sorted(set(result.missions), key=lambda x: x.id)
            subrules = {index: subrule for index, subrule in enumerate(result.subrules)}
            subrule_addition_index = len(subrules)
            for subrule_index, subrule in enumerate(result.subrules):
                if subrule.is_any_rule():
                    existing_missions = set(result.missions)
                    for mission in subrule.missions:
                        if mission not in existing_missions:
                            result.missions.append(mission)
                    for new_subrule in subrule.subrules:
                        assert subrule_addition_index not in subrules
                        subrules[subrule_addition_index] = new_subrule
                        subrule_addition_index += 1
                    for item_name, item_count in subrule.items.items():
                        result.items[item_name] = min(result.items.get(item_name, 999999), item_count)
                    del subrules[subrule_index]
            result.subrules = list(subrules.values())
        return result

    def to_slot_data(self, rule_slot_data: dict[str, 'RuleDataDict']) -> int:
        """
        Serialize the entry rule into slot data.
        Note subrules get added as separate entries in the same dict.
        @returns the index of the added rule, or -1 if nothing was added.
        """
        result: RuleDataDict = {}
        if self.is_always_fulfilled():
            return -1
        target_amount = self.resolve_amount()
        max_amount = len(self.missions) + len(self.subrules) + len(self.items)

        # Mission
        mission_ids = [mission.mission.id for mission in sorted(self.missions, key = lambda mission: mission.min_depth)]
        if mission_ids:
            result["missions"] = mission_ids
        # Subrules
        subrule_ids: list[int] = []
        for subrule in self.subrules:
            if subrule.is_always_fulfilled():
                target_amount -= 1
                max_amount -= 1
                continue
            subrule_id = subrule.to_slot_data(rule_slot_data)
            assert subrule_id >= 0
            subrule_ids.append(subrule_id)
        if subrule_ids:
            result["subrules"] = subrule_ids
        # Items
        item_ids = {str(item_table[item].code): amount for (item, amount) in self.items.items()}
        if item_ids:
            result["items"] = item_ids
        # Amount
        # Small optimization: we don't have to send the the amount if it's the default
        if target_amount < max_amount:
            result["amount"] = target_amount

        rule_id = len(rule_slot_data)
        rule_slot_data[str(rule_id)] = result
        return rule_id

    def find_mandatory_mission(self) -> SC2MOGenMission | None:
        """
        Used for optimizing the entrance graph during generation.
        If a mission is required to be beaten, then an entrance can be attached to only that mission;
        otherwise, all possible required missions need to have a connecting entrance.
        """
        total_requirements = len(self.missions) + len(self.subrules) + len(self.items)
        target_amount = self.resolve_amount()
        if target_amount == total_requirements:
            if self.missions:
                return self.missions[0]
            for subrule in self.subrules:
                candidate = subrule.find_mandatory_mission()
                if candidate is not None:
                    return candidate
        return None

    def __eq__(self, other: Any) -> bool:
        return (
            isinstance(other, EntryRule)
            and self.missions == other.missions
            and self.items == other.items
            and self.subrules == other.subrules
        )

    def __str__(self) -> str:
        return f"EntryRule(missions={self.missions}, items={self.items}, subrules={self.subrules})"

    def __repr__(self) -> str:
        return str(self)


class RuleDataDict(TypedDict, total=False):
    amount: int  # default: all
    missions: list[int]
    subrules: list[int]
    items: dict[str, int]


@dataclass(slots=True)
class RuleClientData:
    missions: list[int] = field(default_factory=list)
    subrules: list[RuleClientData] = field(default_factory=list)
    items: dict[int, int] = field(default_factory=dict)
    amount: int = 0
    _accessible: bool | None = field(default=None, init=False)

    def tooltip(
        self,
        indents: int,
        missions: dict[int, SC2Mission],
        beaten_missions: set[int],
        received_items: Counter[int],
        done_color: str,
        mission_sets_to_names: dict[frozenset, str],
        client_settings: 'ClientSettings',
    ) -> str:
        if not (self.missions or self.subrules or self.items):
            return ""
        MAX_MISSIONS = client_settings.max_mission_requirements_to_display
        INDENT_PER_LEVEL = 4
        indent = " " * indents
        next_indent = " " * (indents + INDENT_PER_LEVEL)
        if not (self.subrules or self.items):
            # Only mission requirements
            if len(self.missions) == 1:
                return f"Beat {missions[self.missions[0]].mission_name}"
            if self.amount == len(self.missions):
                result = [f"Beat all of:"]
            else:
                result = [f"Beat {self.amount} of:"]
            mission_set = frozenset(self.missions)
            if mission_set in mission_sets_to_names:
                beaten = len(beaten_missions.intersection(mission_set))
                result.append(f"{indent}- {mission_sets_to_names[mission_set]} ({beaten}/{len(mission_set)})")
            else:
                if len(self.missions) <= MAX_MISSIONS:
                    missions_to_display = self.missions
                    display_summary = False
                else:
                    missions_to_display = self.missions[:MAX_MISSIONS-1]
                    display_summary = True
                for mission in missions_to_display:
                    if mission in beaten_missions:
                        result.append(f"{indent}- [color={done_color}]{missions[mission].mission_name}[/color]")
                    else:
                        result.append(f"{indent}- {missions[mission].mission_name}")
                if display_summary:
                    remaining_missions = self.missions[len(missions_to_display):]
                    beaten = len(beaten_missions.intersection(remaining_missions))
                    result.append(f"{indent}- {len(remaining_missions)} more missions ({beaten} beaten)")
            return "\n".join(result)

        if not (self.missions or self.items):
            # Only subrules
            if len(self.subrules) == 1:
                return self.subrules[0].tooltip(
                    indents,
                    missions,
                    beaten_missions,
                    received_items,
                    done_color,
                    mission_sets_to_names,
                    client_settings,
                )
            if self.amount == len(self.subrules):
                result = [f"Satisfy all of:"]
            else:
                result = [f"Satisfy {self.amount} of:"]
            for subrule in self.subrules:
                sub_tooltip = subrule.tooltip(
                    indents+INDENT_PER_LEVEL,
                    missions,
                    beaten_missions,
                    received_items,
                    done_color,
                    mission_sets_to_names,
                    client_settings,
                )
                if subrule.is_accessible(beaten_missions, received_items):
                    result.append(f"{next_indent}- [color={done_color}]{sub_tooltip}[/color]")
                else:
                    result.append(f"{next_indent}- {sub_tooltip}")
            return "\n".join(result)

        if not (self.missions or self.subrules):
            # Only item requirements
            if len(self.items) == 1:
                item_code, item_count = next(iter(self.items.items()))
                item_name = ITEM_ID_TO_NAME.get(item_code, f"Unrecognized item {item_code}")
                count_str = ""
                if item_count != 1:
                    count_str = f"{item_count}x "
                return f"Find {count_str}{item_name}"
            if self.amount == len(self.items):
                result = [f"Find all of:"]
            else:
                result = [f"Find {self.amount} of:"]
            for item_code, item_count in self.items.items():
                item_name = ITEM_ID_TO_NAME.get(item_code, f"Unrecognized item {item_code}")
                count_str = ""
                if item_count != 1:
                    count_str = f"{item_count}x "
                if received_items[item_code] >= item_count:
                    result.append(f"{indent}- [color={done_color}]{count_str}{item_name}[/color]")
                else:
                    result.append(f"{indent}- {count_str}{item_name}")
            return "\n".join(result)

        # Combination
        if self.amount == len(self.missions) + len(self.subrules) + len(self.items):
            result = ["Satisfy all of:"]
        else:
            result = [f"Satisfy {self.amount} of:"]
        mission_set = frozenset(self.missions)
        if mission_set in mission_sets_to_names:
            beaten = len(beaten_missions.intersection(mission_set))
            result.append(f"{indent}- {mission_sets_to_names[mission_set]} ({beaten}/{len(mission_set)})")
        else:
            if len(self.missions) <= MAX_MISSIONS:
                missions_to_display = self.missions
                display_summary = False
            else:
                missions_to_display = self.missions[:MAX_MISSIONS-1]
                display_summary = True
            for mission in missions_to_display:
                if mission in beaten_missions:
                    result.append(f"{indent}- [color={done_color}]Beat {missions[mission].mission_name}[/color]")
                else:
                    result.append(f"{indent}- Beat {missions[mission].mission_name}")
            if display_summary:
                remaining_missions = self.missions[len(missions_to_display):]
                beaten = len(beaten_missions.intersection(remaining_missions))
                result.append(f"{indent}- {len(remaining_missions)} more missions ({beaten} beaten)")
        for subrule in self.subrules:
            sub_tooltip = subrule.tooltip(
                indents+INDENT_PER_LEVEL,
                missions,
                beaten_missions,
                received_items,
                done_color,
                mission_sets_to_names,
                client_settings,
            )
            if subrule.is_accessible(beaten_missions, received_items):
                result.append(f"{indent}- [color={done_color}]{sub_tooltip}[/color]")
            else:
                result.append(f"{indent}- {sub_tooltip}")
        for item_code, item_count in self.items.items():
            item_name = ITEM_ID_TO_NAME.get(item_code, f"Unrecognized item {item_code}")
            count_str = ""
            if item_count != 1:
                count_str = f"{item_count}x "
            if received_items[item_code] >= item_count:
                result.append(f"{indent}- [color={done_color}]Find {count_str}{item_name}[/color]")
            else:
                result.append(f"{indent}- Find {count_str}{item_name}")
        return "\n".join(result)

    def shows_single_rule(self) -> bool:
        return len(self.missions) + len(self.subrules) + len(self.items) == 1

    def _is_accessible(self, beaten_missions: set[int], received_items: dict[int, int]) -> bool:
        satisfied = 0
        for mission in self.missions:
            if mission in beaten_missions:
                satisfied += 1
        for item_code, item_count in self.items.items():
            if received_items[item_code] >= item_count:
                satisfied += 1
        for subrule in self.subrules:
            if subrule.is_accessible(beaten_missions, received_items):
                satisfied += 1
        return satisfied >= self.amount

    def is_accessible(self, beaten_missions: set[int], received_items: dict[int, int]) -> bool:
        if self._accessible is None:
            self._accessible = self._is_accessible(beaten_missions, received_items)
        return self._accessible

    def reset_accessibility_cache(self) -> None:
        self._accessible = None

    @staticmethod
    def empty() -> RuleClientData:
        return EMPTY_ENTRY_RULE


EMPTY_ENTRY_RULE = RuleClientData(missions=(), subrules=())  # type: ignore[arg-type]

"""
Contains the complex data manipulation functions for mission order generation and Archipelago region creation.
Incoming data is validated to match specifications in .options.py.
The functions here are called from ..regions.py.
"""

from typing import Any, Callable, TYPE_CHECKING, cast
import logging
from dataclasses import dataclass, field
from collections import Counter

from BaseClasses import Location, Region, Entrance
from ..mission_tables import (
    SC2Race,
    SC2Campaign,
    SC2Mission,
    MissionFlag,
    lookup_name_to_mission,
    lookup_id_to_mission,
)
from ..item.item_tables import named_layout_key_item_table, named_campaign_key_item_table
from ..item import item_names
from ..tables import HeroFlag, HeroOptions, StabilityOptions
from .nodes import (
    MissionOrderNode,
    SC2MOGenMissionOrder,
    SC2MOGenCampaign,
    SC2MOGenLayout,
    SC2MOGenMission,
    parent_id,
)
from .entry_rules import EntryRule, SubRuleEntryRule, ItemEntryRule, CountMissionsEntryRule
from .mission_pools import (
    SC2MOGenMissionPools, Difficulty, modified_difficulty_thresholds, STANDARD_DIFFICULTY_FILL_ORDER
)
from Options import OptionError
from .options import GENERIC_KEY_NAME, GENERIC_PROGRESSIVE_KEY_NAME
from .. import options
from .. import locations
from ..rules_mapping import RuleSignature, NO_LOGIC_RULE_SIGNATURE, EMPTY_RULE, LOCATION_TO_RULE
from ..rule_helpers import and_2_rules, and_3_rules

if TYPE_CHECKING:
    from .. import SC2World
    from BaseClasses import CollectionState
    from .types import EntryRuleDict


logger = logging.getLogger("Starcraft 2")


@dataclass(slots=True)
class EventData:
    victory_location: locations.Sc2Location


@dataclass(slots=True)
class VictoryCacheData:
    index: int
    victory_location: locations.Sc2Location


@dataclass(slots=True)
class StarterCacheData:
    index: int
    victory_location: locations.Sc2Location


@dataclass(slots=True)
class LocationData:
    info: locations.Sc2Location | EventData | VictoryCacheData | StarterCacheData
    type: locations.LocationType = field(init=False)
    location: Location | None = None
    flags: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.info, EventData):
            self.type = locations.LocationType.EVENT
        elif isinstance(self.info, VictoryCacheData):
            self.type = locations.LocationType.VICTORY_CACHE
        elif isinstance(self.info, StarterCacheData):
            self.type = locations.LocationType.STARTER_CACHE
        else:
            self.type = self.info.type

    def name(self) -> str:
        if isinstance(self.info, EventData):
            return f"Beat {self.info.victory_location.mission.mission_name}"
        elif isinstance(self.info, VictoryCacheData):
            return locations.victory_cache_location_name(self.info.victory_location, self.info.index)
        elif isinstance(self.info, StarterCacheData):
            return locations.starter_cache_location_name(self.info.victory_location.mission, self.info.index)
        else:
            return self.info.global_name()

    def code(self) -> int | None:
        if isinstance(self.info, EventData):
            return None
        elif isinstance(self.info, VictoryCacheData):
            return self.info.victory_location.id + locations.VICTORY_CACHE_OFFSET + self.info.index
        elif isinstance(self.info, StarterCacheData):
            return self.info.victory_location.id + locations.STARTER_CACHE_OFFSET + self.info.index
        else:
            return self.info.id


def resolve_unlocks(mission_order: SC2MOGenMissionOrder) -> None:
    """Parses a mission order's entry rule dicts into entry rule objects."""
    rolling_rule_id = 0
    for campaign in mission_order.campaigns:
        entry_rule: 'EntryRuleDict' = {
            "rules": campaign.option_entry_rules,
            "amount": -1
        }
        campaign.entry_rule = cast(
            SubRuleEntryRule,
            _dict_to_entry_rule(mission_order, entry_rule, campaign, rolling_rule_id)
        )
        rolling_rule_id += 1
        for layout in campaign.layouts:
            entry_rule = {
                "rules": layout.option_entry_rules,
                "amount": -1
            }
            layout.entry_rule = cast(
                SubRuleEntryRule,
                _dict_to_entry_rule(mission_order, entry_rule, layout, rolling_rule_id)
            )
            rolling_rule_id += 1
            for mission in layout.missions:
                entry_rule = {
                    "rules": mission.option_entry_rules,
                    "amount": -1
                }
                mission.entry_rule = cast(
                    SubRuleEntryRule,
                    _dict_to_entry_rule(mission_order, entry_rule, mission, rolling_rule_id)
                )
                rolling_rule_id += 1
                # Manually make a rule for prev missions
                if len(mission.prev) > 0:
                    mission.entry_rule.target_amount += 1
                    mission.entry_rule.rules_to_check.append(CountMissionsEntryRule(mission.prev, 1, mission.prev))


def _dict_to_entry_rule(
    mission_order: SC2MOGenMissionOrder,
    data: 'EntryRuleDict',
    start_node: MissionOrderNode,
    rule_id: int = -1
) -> EntryRule:
    """Tries to create an entry rule object from an entry rule dict. The structure of these dicts is validated in .options.py."""
    if "items" in data:
        items: dict[str, int] = data["items"]
        has_generic_key = False
        for (item, amount) in items.items():
            if item.casefold() == GENERIC_KEY_NAME or item.casefold().startswith(GENERIC_PROGRESSIVE_KEY_NAME):
                has_generic_key = True
                continue # Don't try to lock the generic key
            if item in mission_order.items_to_lock:
                # Lock the greatest required amount of each item
                mission_order.items_to_lock[item] = max(mission_order.items_to_lock[item], amount)
            else:
                mission_order.items_to_lock[item] = amount
        rule = ItemEntryRule(items)
        if has_generic_key:
            mission_order.keys_to_resolve.setdefault(start_node, []).append(rule)
        return rule
    if "rules" in data:
        rules = [_dict_to_entry_rule(mission_order, subrule, start_node) for subrule in data["rules"]]
        return SubRuleEntryRule(rules, data["amount"], rule_id)
    if "scope" in data:
        objects: list[tuple[MissionOrderNode, str]] = []
        for address in data["scope"]:
            resolved = _resolve_address(mission_order, address, start_node)
            objects.extend((obj, address) for obj in resolved)
        missions: list[SC2MOGenMission] = []
        visual_reqs: list[str | SC2MOGenMission] = []
        amount = data["amount"]
        for obj, address in objects:
            if isinstance(obj, SC2MOGenMission):
                if not obj.option_empty:
                    missions.append(obj)
                    visual_reqs.append(obj)
            else:
                if amount > 0:
                    this_node_missions = [mission for mission in obj.get_missions() if not mission.option_empty]
                    missions.extend(this_node_missions)
                    visual_reqs.append(obj.get_visual_requirement(start_node))
                else:
                    obj.important_beat_event = True
                    exits = [mission for mission in obj.get_exits() if not mission.option_empty]
                    if not exits:
                        raise OptionError(
                            f"Address \"{address}\" found an unbeatable object. "
                            "This likely means the address contains too many '..' terms."
                        )
                    missions.extend(exits)
                    visual_reqs.append(obj.get_visual_requirement(start_node))
        if len(missions) == 0:
            raise OptionError(f"Count rule did not find any missions at scopes: {data['scope']}")
        if amount < 0:
            amount = len(missions)
        return CountMissionsEntryRule(missions, amount, visual_reqs)
    raise OptionError(f"Invalid data for entry rule: {data}")


def _resolve_address(mission_order: SC2MOGenMissionOrder, address: str, start_node: MissionOrderNode) -> list[MissionOrderNode]:
    """Tries to find a node in the mission order by following the given address."""
    if address.startswith(".."):
        cursor = start_node.id
    elif address.startswith("."):
        # Relative address, starts from searching object
        cursor = parent_id(start_node.id)
    else:
        # Absolute address, starts from the top
        cursor = mission_order.id
    address_so_far = ""
    id_to_node = mission_order.get_id_to_node()
    terms = address.split("/")
    search_info: tuple[SC2MOGenMission, SC2MOGenLayout] | tuple[()]
    if isinstance(start_node, SC2MOGenMission):
        parent_node = id_to_node[parent_id(start_node.id)]
        assert isinstance(parent_node, SC2MOGenLayout)
        search_info = (start_node, parent_node)
    else:
        search_info = ()
    for index, term in enumerate(terms):
        address_so_far = "/".join(terms[:index+1])
        term = term.strip()
        if not term:
            continue
        int_term: int | None = None
        try:
            int_term = int(term)
        except:
            pass
        if term == ".":
            continue
        elif term == "..":
            cursor = parent_id(cursor)
        elif int_term is not None and int_term >= 0:
            element = id_to_node[cursor]
            if int_term >= len(element.children()):
                raise OptionError(
                    f'Address "{address_so_far}" (from "{address}") is out of range; '
                    f'container only has {len(element.children())} children'
                )
            cursor = (*cursor, int(term))
            if cursor not in id_to_node:
                raise OptionError(f'Address "{address_so_far}" (from "{address}") points to a node that doesn\'t exist')
        elif int_term is not None:
            element = id_to_node[cursor]
            normalized_term = len(element.children()) + int_term
            if normalized_term < 0:
                raise OptionError(
                    f'Address "{address_so_far}" (from "{address}") is out of range; '
                    f'container only has {len(element.children())} children'
                )
            cursor = (*cursor, normalized_term)
            if cursor not in id_to_node:
                raise OptionError(f'Address "{address_so_far}" (from "{address}") points to a node that doesn\'t exist')
        else:
            element = id_to_node[cursor]
            if isinstance(element, SC2MOGenMission):
                raise OptionError(f"Address \"{address_so_far}\" (from \"{address}\") tried to find a child for a mission.")
            search_result = element.search(term, search_info)
            if len(search_result) == 0:
                raise OptionError(f"Address \"{address_so_far}\" (from \"{address}\") could not find a child node.")
            if len(search_result) > 1:
                # Layouts are allowed to end with multiple missions via an index function
                if index >= len(terms) - 1:
                    return search_result
                raise OptionError(
                    f"Address \"{address_so_far}\" (from \"{address}\") found more than one child node. "
                    "This is only allowed if the address has no further terms."
                )
            cursor = search_result[0].id
        if cursor == start_node.id:
            raise OptionError(
                f"Address \"{address_so_far}\" (from \"{address}\") returned to original object. "
                "This is not allowed to avoid circular requirements."
            )
    result = id_to_node.get(cursor)
    if result is None:
        return []
    return [result]


########################


def fill_depths(mission_order: SC2MOGenMissionOrder) -> None:
    """
    Flood-fills the mission order by following its entry rules to determine the depth of all nodes.
    This also ensures theoretical total accessibility of all nodes, but this is allowed to be violated by item placement and the accessibility setting.
    """
    accessible_campaigns: set[SC2MOGenCampaign] = {campaign for campaign in mission_order.campaigns if campaign.is_always_unlocked(in_region_creation=True)}
    next_campaigns: set[SC2MOGenCampaign] = set(mission_order.campaigns).difference(accessible_campaigns)

    accessible_layouts: set[SC2MOGenLayout] = {
        layout
        for campaign in accessible_campaigns for layout in campaign.layouts
        if layout.is_always_unlocked(in_region_creation=True)
    }
    next_layouts: set[SC2MOGenLayout] = {layout for campaign in accessible_campaigns for layout in campaign.layouts}.difference(accessible_layouts)

    next_missions: set[SC2MOGenMission] = {mission for layout in accessible_layouts for mission in layout.entrances}
    beaten_missions: set[SC2MOGenMission] = set()

    # Sanity check: Can any missions be accessed?
    if len(next_missions) == 0:
        raise Exception("Mission order has no possibly accessible missions")

    iterations = 0
    while len(next_missions) > 0:
        # Check for accessible missions
        cur_missions: set[SC2MOGenMission] = {
            mission for mission in next_missions
            if mission.is_unlocked(beaten_missions, in_region_creation=True)
        }
        if len(cur_missions) == 0:
            raise Exception(f"Mission order ran out of accessible missions during iteration {iterations}")
        next_missions.difference_update(cur_missions)
        # Set the depth counters of all currently accessible missions
        new_beaten_missions: set[SC2MOGenMission] = set()
        while len(cur_missions) > 0:
            mission = cur_missions.pop()
            new_beaten_missions.add(mission)
            # If the beaten missions at depth X unlock a mission, said mission can be beaten at depth X+1
            mission.min_depth = mission.entry_rule.get_depth(beaten_missions) + 1
            new_next = [
                next_mission for next_mission in mission.next if not (
                    next_mission in cur_missions
                    or next_mission in beaten_missions
                    or next_mission in new_beaten_missions
                )
            ]
            next_missions.update(new_next)

        # Any campaigns/layouts/missions added after this point will be seen in the next iteration at the earliest
        iterations += 1
        beaten_missions.update(new_beaten_missions)

        # Check for newly accessible campaigns & layouts
        new_campaigns: set[SC2MOGenCampaign] = set()
        for campaign in next_campaigns:
            if campaign.is_unlocked(beaten_missions, in_region_creation=True):
                new_campaigns.add(campaign)
        for campaign in new_campaigns:
            accessible_campaigns.add(campaign)
            next_layouts.update(campaign.layouts)
            next_campaigns.remove(campaign)
            for layout in campaign.layouts:
                layout.entry_rule.min_depth = campaign.entry_rule.get_depth(beaten_missions)
        new_layouts: set[SC2MOGenLayout] = set()
        for layout in next_layouts:
            if layout.is_unlocked(beaten_missions, in_region_creation=True):
                new_layouts.add(layout)
        for layout in new_layouts:
            accessible_layouts.add(layout)
            next_missions.update(layout.entrances)
            next_layouts.remove(layout)
            for mission in layout.entrances:
                mission.entry_rule.min_depth = layout.entry_rule.get_depth(beaten_missions)

    # Make sure we didn't miss anything
    assert len(accessible_campaigns) == len(mission_order.campaigns)
    assert len(accessible_layouts) == sum(len(campaign.layouts) for campaign in mission_order.campaigns)
    total_missions = sum(
        len([mission for mission in layout.missions if not mission.option_empty])
        for campaign in mission_order.campaigns for layout in campaign.layouts
    )
    assert len(beaten_missions) == total_missions, f'Can only access {len(beaten_missions)} missions out of {total_missions}'

    # Fill campaign/layout depth values as min/max of their children
    for campaign in mission_order.campaigns:
        for layout in campaign.layouts:
            depths = [mission.min_depth for mission in layout.missions if not mission.option_empty]
            layout.min_depth = min(depths)
            layout.max_depth = max(depths)
        campaign.min_depth = min(layout.min_depth for layout in campaign.layouts)
        campaign.max_depth = max(layout.max_depth for layout in campaign.layouts)
    mission_order.max_depth = max(campaign.max_depth for campaign in mission_order.campaigns)


########################


def resolve_difficulties(mission_order: SC2MOGenMissionOrder) -> None:
    """Determines the concrete difficulty of all mission slots."""
    for campaign in mission_order.campaigns:
        for layout in campaign.layouts:
            if layout.option_min_difficulty == Difficulty.RELATIVE:
                min_diff = campaign.option_min_difficulty
                if min_diff == Difficulty.RELATIVE:
                    min_depth = 0
                else:
                    min_depth = campaign.min_depth
            else:
                min_diff = layout.option_min_difficulty
                min_depth = layout.min_depth

            if layout.option_max_difficulty == Difficulty.RELATIVE:
                max_diff = campaign.option_max_difficulty
                if max_diff == Difficulty.RELATIVE:
                    max_depth = mission_order.max_depth
                else:
                    max_depth = campaign.max_depth
            else:
                max_diff = layout.option_max_difficulty
                max_depth = layout.max_depth

            depth_range = max_depth - min_depth
            if depth_range == 0:
                # This can happen if layout size is 1 or layout is all entrances
                # Use minimum difficulty in this case
                depth_range = 1
            # If min/max aren't relative, assume the limits are meant to show up
            layout_thresholds = modified_difficulty_thresholds(min_diff, max_diff)
            thresholds = sorted(layout_thresholds.keys())

            for mission in layout.missions:
                if mission.option_empty:
                    continue
                if len(mission.option_mission_pool) == 1:
                    mission_order.fixed_missions.append(mission)
                    continue
                if mission.option_difficulty == Difficulty.RELATIVE:
                    mission_thresh = int((mission.min_depth - min_depth) * 100 / depth_range)
                    for i in range(len(thresholds)):
                        if thresholds[i] > mission_thresh:
                            mission.option_difficulty = layout_thresholds[thresholds[i - 1]]
                            break
                        mission.option_difficulty = layout_thresholds[thresholds[-1]]
                mission_order.sorted_missions[mission.option_difficulty].append(mission)


########################


def fill_missions(
    mission_order: SC2MOGenMissionOrder,
    mission_pools: SC2MOGenMissionPools,
    world: 'SC2World',
    locked_missions: list[str],
    location_cache: list[Location],
    locations_per_region: dict[str, list[LocationData]],
) -> None:
    """
    Places missions in all non-empty mission slots.
    Also responsible for creating Archipelago regions & locations for placed missions.
    """
    regions: list[Region] = [
        _create_region(world, locations_per_region, location_cache, world.origin_region_name)
    ]
    locked_ids = [lookup_name_to_mission[mission].id for mission in locked_missions]
    prefer_close_difficulty = world.options.difficulty_curve.value == world.options.difficulty_curve.option_standard
    id_to_node = mission_order.get_id_to_node()

    def set_mission_in_slot(slot: SC2MOGenMission, mission: SC2Mission):
        slot.mission = mission
        slot.region = _create_region(world, locations_per_region, location_cache, mission.mission_name, slot)

    # Resolve slots with set mission names
    for mission_slot in mission_order.fixed_missions:
        mission_id = mission_slot.option_mission_pool.pop()
        # Remove set mission from locked missions
        locked_ids = [locked for locked in locked_ids if locked != mission_id]
        mission = lookup_id_to_mission[mission_id]
        if mission in mission_pools.get_used_missions():
            raise OptionError(
                f"Mission slot at address \"{mission_slot.get_address_to_node(id_to_node)}\" "
                "tried to plando an already plando'd mission."
            )
        mission_pools.pull_specific_mission(mission)
        set_mission_in_slot(mission_slot, mission)
        regions.append(mission_slot.region)

    # Shuffle & sort all slots to pick from smallest to biggest pool with tie-breaks by difficulty (lowest to highest), then randomly
    # Additionally sort goals by difficulty (highest to lowest) with random tie-breaks
    sorted_goals: list[SC2MOGenMission] = []
    for difficulty in sorted(mission_order.sorted_missions.keys()):
        world.random.shuffle(mission_order.sorted_missions[difficulty])
        sorted_goals.extend(mission for mission in mission_order.sorted_missions[difficulty] if mission in mission_order.goal_missions)
    # Sort slots by difficulty, with difficulties sorted by fill order
    # standard curve/close difficulty fills difficulties out->in, uneven fills easy->hard
    if prefer_close_difficulty:
        all_slots = [slot for diff in STANDARD_DIFFICULTY_FILL_ORDER for slot in mission_order.sorted_missions[diff]]
    else:
        all_slots = [slot for diff in sorted(mission_order.sorted_missions.keys()) for slot in mission_order.sorted_missions[diff]]
    # Pick slots with a constrained mission pool first
    all_slots.sort(key = lambda slot: len(slot.option_mission_pool.intersection(mission_pools.master_list)))
    sorted_goals.reverse()

    # Randomly assign locked missions to appropriate difficulties
    slots_for_locked: dict[int, list[SC2MOGenMission]] = {locked: [] for locked in locked_ids}
    for mission_slot in all_slots:
        allowed_locked = mission_slot.option_mission_pool.intersection(locked_ids)
        for locked in allowed_locked:
            slots_for_locked[locked].append(mission_slot)
    for (locked, allowed_slots) in slots_for_locked.items():
        locked_mission = lookup_id_to_mission[locked]
        allowed_slots = [slot for slot in allowed_slots if slot in all_slots]
        if len(allowed_slots) == 0:
            logger.warning(f"SC2: Locked mission \"{locked_mission.mission_name}\" is not allowed in any remaining spot and will not be placed.")
            continue
        # This inherits the earlier sorting, but is now sorted again by relative difficulty
        # The result is a sorting in order of nearest difficulty (preferring lower), then by smallest pool, then randomly
        allowed_slots.sort(key = lambda slot: abs(slot.option_difficulty - locked_mission.pool + 1))
        # The first slot should be most appropriate
        mission_slot = allowed_slots[0]
        mission_pools.pull_specific_mission(locked_mission)
        set_mission_in_slot(mission_slot, locked_mission)
        regions.append(mission_slot.region)
        all_slots.remove(mission_slot)
        if mission_slot in sorted_goals:
            sorted_goals.remove(mission_slot)

    # Pick goal missions first with stricter difficulty matching, and starting with harder goals
    for goal_slot in sorted_goals:
        try:
            mission = mission_pools.pull_random_mission(
                world, goal_slot, id_to_node, prefer_close_difficulty=True
            )
            set_mission_in_slot(goal_slot, mission)
            regions.append(goal_slot.region)
            all_slots.remove(goal_slot)
        except IndexError:
            raise IndexError(
                f"Slot at address \"{goal_slot.get_address_to_node(id_to_node)}\" "
                f"ran out of possible missions to place with {len(all_slots)} empty slots remaining."
            )

    # Pick random missions
    remaining_count = len(all_slots)
    for mission_slot in all_slots:
        try:
            mission = mission_pools.pull_random_mission(
                world, mission_slot, id_to_node, prefer_close_difficulty=prefer_close_difficulty
            )
            set_mission_in_slot(mission_slot, mission)
            regions.append(mission_slot.region)
            remaining_count -= 1
        except IndexError:
            raise IndexError(
                f"Slot at address \"{mission_slot.get_address_to_node(id_to_node)}\" "
                f"ran out of possible missions to place with {remaining_count} empty slots remaining."
            )

    world.multiworld.regions += regions


########################


def get_locations_per_region(world: 'SC2World') -> dict[str, list[LocationData]]:
    result: dict[str, list[LocationData]] = {}

    # Filtering out excluded locations
    excluded_location_types = locations.get_location_types(world, options.LocationInclusion.option_disabled)
    excluded_location_flags = locations.get_location_flags(world, options.LocationInclusion.option_disabled)
    chance_location_types = locations.get_location_types(world, options.LocationInclusion.option_half_chance)
    chance_location_flags = locations.get_location_flags(world, options.LocationInclusion.option_half_chance)
    plando_locations = locations.get_plando_locations(world)
    exclude_locations = world.options.exclude_locations.value

    def include_location(location: locations.Sc2Location) -> bool:
        if location.type is locations.LocationType.VICTORY:
            return True
        if location.name in plando_locations:
            return True
        if location.name in exclude_locations:
            return False
        if location.flags & excluded_location_flags:
            return False
        if location.type in excluded_location_types:
            return False
        if location.flags & chance_location_flags:
            if world.random.random() < 0.5:
                return False
        if location.type in chance_location_types:
            if world.random.random() < 0.5:
                return False
        return True

    for location in locations.Sc2Location:
        if not include_location(location):
            continue
        # Regular location data
        mission_name = location.mission.mission_name
        result.setdefault(mission_name, []).append(LocationData(location))
        if location.type == locations.LocationType.VICTORY:
            # Beat event
            result[mission_name].append(LocationData(EventData(location)))
            # Victory cache
            for cache_index in range(locations.NUM_VICTORY_CACHE_LOCATIONS):
                result[mission_name].append(LocationData(VictoryCacheData(cache_index, location)))

    return result


def _create_location(
    player: int,
    location_data: LocationData,
    region: Region,
    location_cache: list[Location],
) -> Location:
    location = Location(player, location_data.name(), location_data.code(), region)
    location_data.location = location

    location_cache.append(location)
    return location


def _create_region(
    world: 'SC2World',
    locations_per_region: dict[str, list['LocationData']],
    location_cache: list[Location],
    name: str,
    slot: SC2MOGenMission | None = None,  # None for menu/global locations
) -> Region:
    region = Region(name, world.player, world.multiworld)

    from ..locations import LocationType
    if slot is None:
        target_victory_cache_locations = 0
    else:
        target_victory_cache_locations = slot.option_victory_cache
    victory_cache_locations = 0

    for location_data in locations_per_region.get(name, ()):
        assert slot is not None
        if location_data.type == LocationType.VICTORY_CACHE:
            if victory_cache_locations >= target_victory_cache_locations:
                continue
            victory_cache_locations += 1
        location = _create_location(world.player, location_data, region, location_cache)
        region.locations.append(location)

    return region


########################


STORY_HEROES = {
    SC2Mission.GHOST_OF_A_CHANCE: HeroFlag.NOVA,
    SC2Mission.THE_INFINITE_CYCLE: HeroFlag.ARTANIS,
    SC2Mission.TEMPLAR_S_RETURN: HeroFlag.ARTANIS,
}


def mission_heroes(mission: SC2Mission, presence: dict[SC2Mission, HeroFlag],
                   replacements: HeroFlag = HeroFlag.NONE) -> HeroFlag:
    if MissionFlag.HeroSystemUnsupported not in mission.flags:
        return presence.get(mission, HeroFlag.NONE)
    # Scripted missions ignore generic placement but can retain another hero (e.g. Kerrigan).
    heroes = STORY_HEROES.get(mission, HeroFlag.NONE) & replacements
    if MissionFlag.Nova in mission.flags:
        heroes |= HeroFlag.NOVA
    if MissionFlag.Kerrigan in mission.flags:
        heroes |= HeroFlag.KERRIGAN
    if MissionFlag.Artanis in mission.flags:
        heroes |= HeroFlag.ARTANIS
    return heroes


def resolve_story_heroes(selected: set[str], presence: dict[SC2Mission, HeroFlag]) -> HeroFlag:
    # Resolve Auto before applying replacements so a story mission cannot enable itself.
    elsewhere = HeroFlag.NONE
    for mission in presence:
        elsewhere |= mission_heroes(mission, presence)
    result = HeroFlag.NONE
    for name, flag in ((HeroOptions.NOVA, HeroFlag.NOVA), (HeroOptions.ARTANIS, HeroFlag.ARTANIS)):
        if name in selected or (f"{name} Auto" in selected and flag & elsewhere):
            result |= flag
    return result


def initialize_hero_presence(world: 'SC2World', mission_order: SC2MOGenMissionOrder) -> None:
    campaign_hero_presence = _calculate_hero_presence(
        world.options.hero_presence.value,
        world.options.enabled_heroes.value
    )
    missions = [mission.mission for mission in mission_order.get_missions() if not mission.option_empty]
    world.hero_presence = _calculate_mission_hero_presence(
        campaign_hero_presence,
        missions,
    )
    _apply_hero_presence_override(
        world.hero_presence,
        HeroFlag.KERRIGAN,
        world.options.kerrigan_presence.value,
        HeroOptions.KERRIGAN in world.options.enabled_heroes.value,
    )
    _apply_hero_presence_override(
        world.hero_presence,
        HeroFlag.NOVA,
        world.options.nova_presence.value,
        HeroOptions.NOVA in world.options.enabled_heroes.value,
    )
    _apply_hero_presence_override(
        world.hero_presence,
        HeroFlag.ARTANIS,
        world.options.artanis_presence.value,
        HeroOptions.ARTANIS in world.options.enabled_heroes.value,
    )
    _apply_custom_mission_order_hero_presence(
        world.hero_presence,
        mission_order.get_missions(),
    )
    assert world.logic
    world.logic.hero_presence = world.hero_presence
    world.logic.story_hero_replacements = resolve_story_heroes(
        world.options.story_hero_replacements.value, world.hero_presence
    )


def _calculate_hero_presence(presence: int, heroes: set[str]) -> dict[SC2Campaign, dict[SC2Race, HeroFlag]]:
    races = [race for race in SC2Race if race != SC2Race.ANY]
    campaigns = [campaign for campaign in SC2Campaign if campaign != SC2Campaign.GLOBAL]
    kerrigan_flag = HeroFlag.KERRIGAN if HeroOptions.KERRIGAN in heroes else HeroFlag.NONE
    nova_flag = HeroFlag.NOVA if HeroOptions.NOVA in heroes else HeroFlag.NONE
    artanis_flag = HeroFlag.ARTANIS if HeroOptions.ARTANIS in heroes else HeroFlag.NONE
    all_flag = kerrigan_flag | nova_flag | artanis_flag
    race_flag = {
        SC2Race.ZERG: kerrigan_flag,
        SC2Race.TERRAN: nova_flag,
        SC2Race.PROTOSS: artanis_flag,
    }
    result: dict[SC2Campaign, dict[SC2Race, HeroFlag]] = {
        campaign: {race: HeroFlag.NONE for race in races} for campaign in campaigns
    }
    if presence == options.HeroPresence.option_anywhere:
        for campaign in campaigns:
            for race in races:
                result[campaign][race] = all_flag
    elif presence == options.HeroPresence.option_same_race:
        for campaign in campaigns:
            for race in races:
                result[campaign][race] = race_flag[race]
    elif presence == options.HeroPresence.option_original_race:
        for race in races:
            result[SC2Campaign.HOTS][race] = kerrigan_flag
            result[SC2Campaign.WOL][race] = nova_flag
            result[SC2Campaign.NCO][race] = nova_flag
            result[SC2Campaign.LOTV][race] = artanis_flag
            result[SC2Campaign.PROLOGUE][race] = artanis_flag
            result[SC2Campaign.PROPHECY][race] = artanis_flag
    elif presence == options.HeroPresence.option_vanilla:
        result[SC2Campaign.HOTS][SC2Race.ZERG] = kerrigan_flag
        result[SC2Campaign.NCO][SC2Race.TERRAN] = nova_flag
    elif presence == options.HeroPresence.option_vanilla_raceswap:
        for race in races:
            result[SC2Campaign.HOTS][race] = race_flag[race]
            result[SC2Campaign.NCO][race] = race_flag[race]
    elif presence == options.HeroPresence.option_vanilla_original_race:
        for race in races:
            result[SC2Campaign.HOTS][race] = kerrigan_flag
            result[SC2Campaign.NCO][race] = nova_flag
    return result


def _calculate_mission_hero_presence(
    campaign_presence: dict[SC2Campaign, dict[SC2Race, HeroFlag]],
    missions: list[SC2Mission],
) -> dict[SC2Mission, HeroFlag]:
    return {
        mission: campaign_presence.get(mission.campaign, {}).get(mission.race, HeroFlag.NONE)
        for mission in missions
    }


def _apply_hero_presence_override(
    presence: dict[SC2Mission, HeroFlag],
    hero: HeroFlag,
    selected_locations: set[str],
    enabled: bool,
) -> None:
    if not selected_locations:
        return

    for mission in presence:
        presence[mission] &= ~hero

    if not enabled:
        return

    for location in selected_locations:
        target = options.HERO_PRESENCE_OPTION_KEYS[location]
        for mission in presence:
            if target.campaign is not None and mission.campaign != target.campaign:
                continue
            if target.race is not None and mission.race != target.race:
                continue
            if target.build_filter == options.HeroPresenceBuildFilter.BUILD and MissionFlag.NoBuild in mission.flags:
                continue
            if target.build_filter == options.HeroPresenceBuildFilter.NO_BUILD and MissionFlag.NoBuild not in mission.flags:
                continue
            presence[mission] |= hero


def _apply_custom_mission_order_hero_presence(
    presence: dict[SC2Mission, HeroFlag],
    mission_slots: list[SC2MOGenMission],
) -> None:
    hero_flags = {
        HeroOptions.KERRIGAN: HeroFlag.KERRIGAN,
        HeroOptions.NOVA: HeroFlag.NOVA,
        HeroOptions.ARTANIS: HeroFlag.ARTANIS,
    }
    for mission_slot in mission_slots:
        if mission_slot.option_empty or mission_slot.option_heroes is None:
            continue

        flag = HeroFlag.NONE
        for hero in mission_slot.option_heroes:
            flag |= hero_flags[hero]
        presence[mission_slot.mission] = flag


########################

def flag_hero_tech(
    world: 'SC2World',
    region_to_location_data: dict[str, list[LocationData]],
    depth_to_missions: dict[int, list[SC2MOGenMission]],
) -> None:
    """
    Set the logic grant_hero_items field such that:
    * All solo hero missions get tech granted if grant story tech is set to grant tech
    * The first 3 missions have hero tech granted
    """
    assert world.logic is not None

    if world.options.grant_story_tech == options.GrantStoryTech.option_grant:
        # Grant Hero tech for all solo hero missions
        SOLO_HERO_MISSIONS = [
            mission for mission in SC2Mission
            if (MissionFlag.HeroSystemUnsupported & mission.flags)
            and mission_heroes(mission, world.hero_presence, world.logic.story_hero_replacements)
        ]
        for x in [
            # Nova
            SC2Mission.THE_ESCAPE,
            SC2Mission.IN_THE_ENEMY_S_SHADOW,
            # Kerrigan
            SC2Mission.BACK_IN_THE_SADDLE,
            SC2Mission.CONVICTION,
            SC2Mission.SUPREME,
            SC2Mission.THE_INFINITE_CYCLE,
        ]:
            assert x in SOLO_HERO_MISSIONS
        ENEMY_INTELLIGENCE_VARIANTS = (
            SC2Mission.ENEMY_INTELLIGENCE,
            SC2Mission.ENEMY_INTELLIGENCE_Z,
            SC2Mission.ENEMY_INTELLIGENCE_P,
        )
        for enemy_intelligence_variant in ENEMY_INTELLIGENCE_VARIANTS:
            if world.hero_presence.get(enemy_intelligence_variant, HeroFlag.NONE) != HeroFlag.NONE:
                SOLO_HERO_MISSIONS.append(enemy_intelligence_variant)
        for mission in SOLO_HERO_MISSIONS:
            locations_data = region_to_location_data.get(mission.mission_name)
            if not locations_data:
                continue
            location_data = locations_data[0]
            assert location_data.type == locations.LocationType.VICTORY
            if location_data.location is None:
                continue
            world.logic.grant_hero_items.add(mission)

    kerrigan_build_missions: set[SC2Mission] = set()
    kerrigan_nobuild_missions: set[SC2Mission] = set()
    nova_build_missions: set[SC2Mission] = set()
    nova_nobuild_missions: set[SC2Mission] = set()
    order = 0
    MAX_GRANT_BREADTH = 2
    for depth, missions in depth_to_missions.items():
        for mission_slot in missions:
            mission_data = mission_slot.mission
            heroes = world.hero_presence.get(mission_data, HeroFlag.NONE)
            if mission_data in STORY_HEROES:
                heroes = mission_heroes(mission_data, world.hero_presence, world.logic.story_hero_replacements)
            # Grant hero items if the HeroStartTech flag is set and the mission is in the first 3
            if (
                depth == 0
                and order < MAX_GRANT_BREADTH
                and (
                    len(heroes) >= 2
                    or world.options.extra_locations.value != options.LocationInclusion.option_enabled
                )
                and MissionFlag.HeroStartTech & mission_data.flags
            ):
                world.logic.grant_hero_items.add(mission_data)
            # Check for Kerrigan missions
            if ((MissionFlag.Kerrigan|MissionFlag.HeroSystemUnsupported) in mission_data.flags
                or HeroFlag.KERRIGAN in heroes
            ):
                if MissionFlag.NoBuild in mission_data.flags:
                    kerrigan_nobuild_missions.add(mission_data)
                else:
                    kerrigan_build_missions.add(mission_data)
            # Check for Nova missions
            if ((MissionFlag.Nova|MissionFlag.HeroSystemUnsupported) in mission_data.flags
                or HeroFlag.NOVA in heroes
            ):
                if MissionFlag.NoBuild in mission_data.flags:
                    nova_nobuild_missions.add(mission_data)
                else:
                    nova_build_missions.add(mission_data)


    # Grant Kerrigan/Nova items in no-builds if they don't appear in a build mission
    # or more than 1 no-build mission
    NOBUILD_STORY_TECH_THRESHOLD = 2
    if not kerrigan_build_missions.difference(world.logic.grant_hero_items):
        if len(kerrigan_nobuild_missions.difference(world.logic.grant_hero_items)) < NOBUILD_STORY_TECH_THRESHOLD:
            for mission in kerrigan_nobuild_missions:
                world.logic.grant_hero_items.add(mission)
    if not nova_build_missions.difference(world.logic.grant_hero_items):
        if len(nova_nobuild_missions.difference(world.logic.grant_hero_items)) < NOBUILD_STORY_TECH_THRESHOLD:
            for mission in nova_nobuild_missions:
                world.logic.grant_hero_items.add(mission)


def _log_location_rule(
    location_data: LocationData, order: int, depth: int, signature: RuleSignature | None = None
) -> None:
    if signature is not None:
        logger.debug(f"{location_data.name():45} | {f'{order}, d{depth}':9} | {signature}")
    else:
        logger.debug(f"{location_data.name():45} | {f'{order}, d{depth}':9} |")


def set_rules(
    world: 'SC2World',
    mission_order: SC2MOGenMissionOrder,
    region_to_location_data: dict[str, list[LocationData]],
    location_cache: list[Location],
) -> None:
    assert world.logic
    depth_to_missions: dict[int, list[SC2MOGenMission]] = {}
    for slot in mission_order.get_missions():
        if slot.option_empty:
            continue
        depth_to_missions.setdefault(slot.min_depth, []).append(slot)
    # Sort by difficulty so easier missions get a lower order
    depth_to_missions = {
        depth: sorted(depth_to_missions[depth], key=lambda mission: mission.mission.pool)
        for depth in sorted(depth_to_missions)
    }
    order = 0
    for depth, mission_slots in depth_to_missions.items():
        for mission_slot in mission_slots:
            logger.debug(f"player {world.player} | {order:3} | depth {depth:3} | {mission_slot.mission.mission_name}")
            order += 1

    # Note(mm): This has to happen before rule resolution so it can look into logic.grant_hero_items
    flag_hero_tech(world, region_to_location_data, depth_to_missions)

    if world.options.detector_items.value == options.DetectorItems.option_auto:
        if (
            world.options.mutator_trap_item_limit.value == 0
            and world.options.mutation_rate_source.value == options.MutationRateSource.option_disabled
        ):
            world.options.detector_items.value = options.DetectorItems.option_disabled
        else:
            world.options.detector_items.value = options.DetectorItems.option_depth_5

    items_per_wa_upgrade = (
        0 if world.options.generic_upgrade_missions > 0 else
        1 if world.options.generic_upgrade_items.value in (
            options.GenericUpgradeItems.option_bundle_unit_class,
            options.GenericUpgradeItems.option_bundle_all,
        ) else
        2
    )
    extra_locations_on = world.options.extra_locations.value == options.LocationInclusion.option_enabled
    vanilla_locations_on = world.options.vanilla_locations.value == options.LocationInclusion.option_enabled
    max_starter_cache_locations_per_mission = {
        (True, True): 4,
        (False, True): 6,
        (True, False): 7,
        (False, False): locations.MAX_NUM_STARTER_CACHE_LOCATIONS,
    }[vanilla_locations_on, extra_locations_on]
    assert max_starter_cache_locations_per_mission <= locations.MAX_NUM_STARTER_CACHE_LOCATIONS
    if not (extra_locations_on and vanilla_locations_on):
        logger.info(
            f"Setting the max starter cache location count to {max_starter_cache_locations_per_mission} "
            f"since vanilla or extra locations are excluded."
        )

    # Note(mm): Capture the minimum number of keys necessary to access the next depth level.
    # Note in practice, more keys can be required to access a depth level,
    # but that will likely result in fill errors down the line if it's a problem,
    # or overcounting starter locations if it isn't.
    min_keys_per_depth = 0
    if world.options.mission_order.value != options.MissionOrder.option_custom:
        if world.options.key_mode.value != options.KeyMode.option_disabled:
            min_keys_per_depth = 1
    elif len(depth_to_missions.get(0, ())) < 3:
        # Depth 0 missions definitionally have no key requirements
        first_depth_mission_slots = depth_to_missions.get(1, [])
        # Theoretically depth 1 can be empty if 3rd mission requires 2 starter missions to both be beaten
        if not first_depth_mission_slots:
            first_depth_mission_slots = depth_to_missions.get(2, [])
        min_keys_per_depth = -1
        for mission_slot in first_depth_mission_slots:
            key_count = _get_key_item_count(mission_slot.entry_rule)
            if min_keys_per_depth < 0 or key_count < min_keys_per_depth:
                min_keys_per_depth = key_count
        if min_keys_per_depth < 0:
            min_keys_per_depth = 0

    starter_locations_enabled = StabilityOptions.STARTER_LOCATIONS in world.options.stability_features.value
    rule_cache: dict[RuleSignature, Callable[['CollectionState'], bool]] = {}
    first_order_of_depth = 0
    # Starter location tracking
    cumulative_used_locations: Counter[SC2Race] = Counter()
    cumulative_locations = 0
    cumulative_starter_locations = 0
    starter_location_bank = 0
    for depth, mission_slots in depth_to_missions.items():
        # Collect the signatures
        location_to_signature: dict[locations.Sc2Location, RuleSignature] = {}
        location_to_count: Counter[locations.Sc2Location] = Counter()
        for order_in_depth, mission_slot in enumerate(mission_slots):
            order = first_order_of_depth + order_in_depth
            mission_data = mission_slot.mission
            mission_locations = region_to_location_data[mission_data.mission_name]

            for location_data in mission_locations:
                if location_data.location is None:
                    continue
                if isinstance(location_data.info, (EventData, StarterCacheData)):
                    continue
                if isinstance(location_data.info, VictoryCacheData):
                    location_to_count[location_data.info.victory_location] += 1
                    if order < 3:
                        _log_location_rule(location_data, order, depth)
                    continue
                location = location_data.info
                rule = LOCATION_TO_RULE.get(location, EMPTY_RULE)
                signature = rule.to_signature(
                    world,
                    mission_data,
                    location,
                    depth,
                    order,
                    world.hero_presence,
                )
                assert location not in location_to_signature or location_to_signature[location] == signature
                location_to_signature[location] = signature
                location_to_count[location] += 1
                if (location_data.type == locations.LocationType.VICTORY
                    or (order < 3 and location_data.type != locations.LocationType.EVENT)
                ):
                    _log_location_rule(location_data, order, depth, signature)

        # Check if starter locations need to be added
        if depth == 0 or order < 3:
            # Consider each faction separately.
            # Factions that are beatable just with their own locations can donate extra locations to
            # missions of factions.
            # This can technically result in starter location overestimation due to hero items being reusable
            starter_locations_per_race: dict[SC2Race, int] = {}
            for race in SC2Race.actual_races():
                item_counts: list[int] = []
                for location, signature in location_to_signature.items():
                    if signature.race != race:
                        continue
                    if (location.type == locations.LocationType.VANILLA
                        or location.type == locations.LocationType.EXTRA
                    ):
                        item_counts.append(
                            signature.estimate_items_required(items_per_wa_upgrade) + min_keys_per_depth * depth
                        )
                    elif location.type == locations.LocationType.VICTORY:
                        item_count = signature.estimate_items_required(items_per_wa_upgrade)
                        # The key needs to appear before entrance to the next depth
                        item_counts.append(item_count + min_keys_per_depth * (depth+1))
                        item_counts.extend([item_count + min_keys_per_depth * depth] * (location_to_count[location]-1))

                item_counts.sort()
                additional_items_required = 0
                for index, item_requirement in enumerate(item_counts):
                    if item_requirement:
                        # Potential pinch point
                        additional_items_required = max(additional_items_required, item_requirement - index)
                if not item_counts:
                    continue
                if additional_items_required:
                    starter_locations_per_race[race] = (
                        additional_items_required - cumulative_used_locations[race]
                    )
                else:
                    # If there is no pinch point, then extra locations can be "donated" to other missions
                    starter_locations_per_race[race] = item_counts[-1] - len(item_counts)
                cumulative_used_locations[race] = max(item_counts[-1], cumulative_used_locations[race])
                cumulative_locations += len(item_counts)
            starter_locations = sum(starter_locations_per_race.values())
            if starter_location_bank > 0:
                # Draw from the bank provided by previous missions
                starter_locations -= starter_location_bank
            if starter_locations < 0:
                starter_locations = 0
            cumulative_starter_locations += starter_locations
            starter_location_bank = (
                -sum(cumulative_used_locations.values())
                + cumulative_locations
                + cumulative_starter_locations
            )
            if starter_locations > 0:
                if starter_locations_enabled:
                    is_statement = "is getting"
                else:
                    is_statement = "would have gotten"
                logger.info(
                    f"Player {world.player} {is_statement} {starter_locations} starter locations "
                    f"for {len(mission_slots)} missions at depth {depth}. "
                    f"Item requirements per race: "
                    + ", ".join((f"{race.get_title()}: {count}" for race, count in starter_locations_per_race.items()))
                )
            if starter_locations_enabled:
                max_num_starter_locations = len(mission_slots) * max_starter_cache_locations_per_mission
                if starter_locations > max_num_starter_locations:
                    if len(mission_slots) == 1:
                        missions_string = f"Mission {mission_slots[0].mission.mission_name} isn't a valid starter mission"
                    else:
                        missions_string = (
                            f"Missions {', '.join(mission_slot.mission.mission_name for mission_slot in mission_slots)} "
                            f"aren't valid starter missions together"
                        )
                    raise OptionError(
                        f"{missions_string} at depth {depth}. "
                        f"It would require {starter_locations} starter locations, "
                        f"but the maximum is {max_num_starter_locations} for {len(mission_slots)} "
                        f"mission{'s' if len(mission_slots) > 1 else ''}.\n"
                        f"==> Required starter location counts per faction: "
                        + ", ".join(
                            (f"{race.get_title()}: {count}"
                            for race, count in starter_locations_per_race.items())
                        )
                    )
                for index in range(starter_locations):
                    starter_cache_index, mission_index = divmod(index, len(mission_slots))
                    mission_slot = mission_slots[mission_index]
                    mission_locations = region_to_location_data[mission_slot.mission.mission_name]
                    assert isinstance(mission_locations[0].info, locations.Sc2Location)
                    new_location_data = LocationData(
                        StarterCacheData(starter_cache_index, mission_locations[0].info)
                    )
                    new_location = _create_location(
                        world.player,
                        new_location_data,
                        mission_slot.region,
                        location_cache
                    )
                    mission_slot.region.locations.append(new_location)
                    mission_locations.append(new_location_data)

        # Set the rules
        for order_in_depth, mission_slot in enumerate(mission_slots):
            order = first_order_of_depth + order_in_depth
            mission_locations = region_to_location_data[mission_slot.mission.mission_name]
            for location_data in mission_locations:
                if location_data.location is None:
                    continue
                if isinstance(location_data.info, (EventData, VictoryCacheData, StarterCacheData)):
                    location = location_data.info.victory_location
                else:
                    location = location_data.info
                if isinstance(location_data.info, StarterCacheData):
                    signature = NO_LOGIC_RULE_SIGNATURE
                    _log_location_rule(location_data, order, depth)
                else:
                    signature = location_to_signature[location]

                rule_func = rule_cache.get(signature)
                if rule_func is None:
                    rule_func = signature.resolve(world.logic, Location.access_rule)
                    rule_cache[signature] = rule_func
                location_data.location.access_rule = rule_func
        first_order_of_depth = order + 1
    return


def _get_key_item_count(entry_rule: SubRuleEntryRule) -> int:
    key_counts: list[int] = []
    for sub_rule in entry_rule.rules_to_check:
        if isinstance(sub_rule, ItemEntryRule):
            key_counts.append(sum(sub_rule.items_to_check.values()))
        elif isinstance(sub_rule, SubRuleEntryRule):
            key_counts.append(_get_key_item_count(sub_rule))
        else:
            key_counts.append(0)
    num_target_rules = entry_rule.target_amount
    if num_target_rules < 0:
        num_target_rules = len(entry_rule.rules_to_check)
    key_count = sum(sorted(key_counts)[:num_target_rules])
    return key_count


########################


def make_connections(mission_order: SC2MOGenMissionOrder, world: 'SC2World'):
    """Creates Archipelago entrances between missions and creates access rules for the generator from entry rule objects."""
    names: dict[str, int] = {}
    player = world.player
    for campaign in mission_order.campaigns:
        for layout in campaign.layouts:
            for mission in layout.missions:
                if not mission.option_empty:
                    mission_uses_rule = mission.entry_rule.target_amount > 0
                    mission_rule = mission.entry_rule.to_lambda(player)
                    mandatory_prereq = mission.entry_rule.find_mandatory_mission()
                    # Only layout entrances need to consider campaign & layout prerequisites
                    if mission.option_entrance:
                        campaign_uses_rule = campaign.entry_rule.target_amount > 0
                        campaign_rule = campaign.entry_rule.to_lambda(player)
                        layout_uses_rule = layout.entry_rule.target_amount > 0
                        layout_rule = layout.entry_rule.to_lambda(player)

                        # Any mandatory prerequisite mission is good enough
                        mandatory_prereq = campaign.entry_rule.find_mandatory_mission() if mandatory_prereq is None else mandatory_prereq
                        mandatory_prereq = layout.entry_rule.find_mandatory_mission() if mandatory_prereq is None else mandatory_prereq

                        # Avoid calling obviously unused lambdas
                        unlock_rule: Callable[['CollectionState'], bool] | None
                        if campaign_uses_rule:
                            if layout_uses_rule:
                                if mission_uses_rule:
                                    unlock_rule = and_3_rules(campaign_rule, layout_rule, mission_rule)
                                else:
                                    unlock_rule = and_2_rules(campaign_rule, layout_rule)
                            else:
                                if mission_uses_rule:
                                    unlock_rule = and_2_rules(campaign_rule, mission_rule)
                                else:
                                    unlock_rule = campaign_rule
                        elif layout_uses_rule:
                            if mission_uses_rule:
                                unlock_rule = and_2_rules(layout_rule, mission_rule)
                            else:
                                unlock_rule = layout_rule
                        elif mission_uses_rule:
                            unlock_rule = mission_rule
                        else:
                            unlock_rule = None
                    elif mission_uses_rule:
                        unlock_rule = mission_rule
                    else:
                        unlock_rule = None

                    # Connect to a discovered mandatory mission if possible
                    if mandatory_prereq is not None:
                        connect(world, names, mandatory_prereq.mission.mission_name, mission.mission.mission_name, unlock_rule)
                    else:
                        # If no mission is known to be mandatory, connect to all previous missions instead
                        for prev_mission in mission.prev:
                            connect(world, names, prev_mission.mission.mission_name, mission.mission.mission_name, unlock_rule)
                        # As a last resort connect to Menu
                        if len(mission.prev) == 0:
                            connect(world, names, "Menu", mission.mission.mission_name, unlock_rule)


def connect(
    world: 'SC2World', used_names: dict[str, int], source: str, target: str,
    rule: Callable | None = None
) -> None:
    source_region = world.get_region(source)
    target_region = world.get_region(target)

    if target not in used_names:
        used_names[target] = 1
        name = target
    else:
        used_names[target] += 1
        name = target + (' ' * used_names[target])

    connection = Entrance(world.player, name, source_region)

    if rule:
        connection.access_rule = rule

    source_region.exits.append(connection)
    connection.connect(target_region)


########################


def resolve_generic_keys(mission_order: SC2MOGenMissionOrder) -> None:
    """
    Replaces placeholder keys in Item entry rules with their concrete counterparts.
    Specifically this handles placing named keys into missions and vanilla campaigns/layouts,
    and assigning correct progression tracks to progressive keys.
    """
    layout_numbered_keys = 1
    campaign_numbered_keys = 1
    progression_tracks: dict[int, list[tuple[MissionOrderNode, ItemEntryRule]]] = {}
    id_to_node = mission_order.get_id_to_node()
    for (node, item_rules) in mission_order.keys_to_resolve.items():
        key_name = node.get_key_name(id_to_node)
        # Generic keys in mission slots should always resolve to an existing key
        # Layouts and campaigns may need to be switched for numbered keys
        if isinstance(node, SC2MOGenLayout) and key_name not in named_layout_key_item_table:
            key_name = item_names._TEMPLATE_NUMBERED_LAYOUT_KEY.format(layout_numbered_keys)
            layout_numbered_keys += 1
        elif isinstance(node, SC2MOGenCampaign) and key_name not in named_campaign_key_item_table:
            key_name = item_names._TEMPLATE_NUMBERED_CAMPAIGN_KEY.format(campaign_numbered_keys)
            campaign_numbered_keys += 1

        for item_rule in item_rules:
            # Swap regular generic key names for the node's proper key name
            item_rule.items_to_check = {
                key_name if item_name.casefold() == GENERIC_KEY_NAME else item_name: amount
                for (item_name, amount) in item_rule.items_to_check.items()
            }
            # Only lock the key if it was actually placed in this rule
            if key_name in item_rule.items_to_check:
                mission_order.items_to_lock[key_name] = max(item_rule.items_to_check[key_name], mission_order.items_to_lock.get(key_name, 0))

            # Sort progressive keys by their given track
            for (item_name, amount) in item_rule.items_to_check.items():
                if item_name.casefold() == GENERIC_PROGRESSIVE_KEY_NAME:
                    progression_tracks.setdefault(amount, []).append((node, item_rule))
                elif item_name.casefold().startswith(GENERIC_PROGRESSIVE_KEY_NAME):
                    track_string = item_name.split()[-1]
                    try:
                        track = int(track_string)
                        progression_tracks.setdefault(track, []).append((node, item_rule))
                    except ValueError:
                        raise ValueError(
                            f"Progression track \"{track_string}\" for progressive key \"{item_name}: {amount}\" is not a valid number. "
                            "Valid formats are:\n"
                            f"- {GENERIC_PROGRESSIVE_KEY_NAME.title()}: X\n"
                            f"- {GENERIC_PROGRESSIVE_KEY_NAME.title()} X: 1"
                        )

    def find_progressive_keys(item_rule: ItemEntryRule, track_to_find: int) -> list[str]:
        return [
            item_name for (item_name, amount) in item_rule.items_to_check.items()
            if (item_name.casefold() == GENERIC_PROGRESSIVE_KEY_NAME and amount == track_to_find) or (
                item_name.casefold().startswith(GENERIC_PROGRESSIVE_KEY_NAME) and
                item_name.split()[-1] == str(track_to_find)
            )
        ]

    def replace_progressive_keys(item_rule: ItemEntryRule, track_to_replace: int, new_key_name: str, new_key_amount: int):
        keys_to_replace = find_progressive_keys(item_rule, track_to_replace)
        new_items_to_check: dict[str, int] = {}
        for (item_name, amount) in item_rule.items_to_check.items():
            if item_name in keys_to_replace:
                new_items_to_check[new_key_name] = new_key_amount
            else:
                new_items_to_check[item_name] = amount
        item_rule.items_to_check = new_items_to_check

    # Change progressive keys to be unique for missions and layouts that request it
    want_unique: dict[MissionOrderNode, list[tuple[MissionOrderNode, ItemEntryRule]]] = {}
    empty_tracks: list[int] = []
    for track in progression_tracks:
        # Sort keys to change by layout
        new_unique_tracks: dict[MissionOrderNode, list[tuple[MissionOrderNode, ItemEntryRule]]] = {}
        for (node, item_rule) in progression_tracks[track]:
            parent = cast(SC2MOGenLayout | SC2MOGenCampaign, id_to_node[parent_id(node.id)])
            if isinstance(node, SC2MOGenMission):
                # Unique tracks for layouts take priority over campaigns
                grandparent = cast(SC2MOGenCampaign| SC2MOGenMissionOrder, id_to_node[parent_id(parent.id)])
                if parent.option_unique_progression_track == track:
                    new_unique_tracks.setdefault(parent, []).append((node, item_rule))
                elif isinstance(grandparent, SC2MOGenCampaign) and grandparent.option_unique_progression_track == track:
                    new_unique_tracks.setdefault(grandparent, []).append((node, item_rule))
            elif isinstance(parent, SC2MOGenCampaign) and parent.option_unique_progression_track == track:
                new_unique_tracks.setdefault(parent, []).append((node, item_rule))
        # Remove found keys from their original progression track
        for (container_node, rule_list) in new_unique_tracks.items():
            for node_and_rule in rule_list:
                progression_tracks[track].remove(node_and_rule)
            want_unique.setdefault(container_node, []).extend(rule_list)
        if len(progression_tracks[track]) == 0:
            empty_tracks.append(track)
    for track in empty_tracks:
        progression_tracks.pop(track)

    # Make sure all tracks that can't have keys have been taken care of
    invalid_tracks: list[int] = [track for track in progression_tracks if track < 1 or track > len(SC2Mission)]
    if len(invalid_tracks) > 0:
        affected_key_list: dict[MissionOrderNode, list[str]] = {}
        for track in invalid_tracks:
            for (node, item_rule) in progression_tracks[track]:
                affected_key_list.setdefault(node, []).extend(
                    f"{key}: {item_rule.items_to_check[key]}" for key in find_progressive_keys(item_rule, track)
                )
        affected_key_list_string = "\n- " + "\n- ".join(
            f"{node.get_address_to_node(id_to_node)}: {affected_keys}"
            for (node, affected_keys) in affected_key_list.items()
        )
        raise ValueError(
            "Some item rules contain progressive keys with invalid tracks:" +
            affected_key_list_string +
            f"\nPossible solutions are changing the tracks of affected keys to be in the range from 1 to {len(SC2Mission)}, "
            "or changing the unique_progression_track of containing campaigns/layouts to match the invalid tracks."
        )

    # Assign new free progression tracks to nodes in definition order
    next_free = 1
    nodes_to_assign = list(want_unique.keys())
    while len(want_unique) > 0:
        while next_free in progression_tracks:
            next_free += 1
        container_node = nodes_to_assign.pop(0)
        # It's guaranteed by the sorting above that the container is either a layout or a campaign
        assert isinstance(container_node, (SC2MOGenLayout, SC2MOGenCampaign))
        progression_tracks[next_free] = want_unique.pop(container_node)
        # Replace the affected keys in nodes with their correct counterparts
        key_name = f"{GENERIC_PROGRESSIVE_KEY_NAME} {next_free}"
        for (node, item_rule) in progression_tracks[next_free]:
            replace_progressive_keys(item_rule, container_node.option_unique_progression_track, key_name, 1)

    # Give progressive keys a more fitting name if there's only one track and they all apply to the same type of node
    progressive_flavor_name: str | None = None
    if len(progression_tracks) == 1:
        if all(isinstance(node, SC2MOGenLayout) for rule_list in progression_tracks.values() for (node, _) in rule_list):
            progressive_flavor_name = item_names.PROGRESSIVE_QUESTLINE_KEY
        elif all(isinstance(node, SC2MOGenMission) for rule_list in progression_tracks.values() for (node, _) in rule_list):
            progressive_flavor_name = item_names.PROGRESSIVE_MISSION_KEY

    for (track, rule_list) in progression_tracks.items():
        key_name = item_names._TEMPLATE_PROGRESSIVE_KEY.format(track) if progressive_flavor_name is None else progressive_flavor_name
        # Determine order in which the rules should unlock
        ordered_item_rules: list[list[ItemEntryRule]] = []
        if not any(isinstance(node, SC2MOGenMission) for (node, _) in rule_list):
            # No rule on this track belongs to a mission, so the rules can be kept in definition order
            ordered_item_rules = [[item_rule] for (_, item_rule) in rule_list]
        else:
            # At least one rule belongs to a mission
            # Sort rules by the depth of their nodes, ties get the same amount of keys
            depth_to_rules: dict[int, list[ItemEntryRule]] = {}
            for (node, item_rule) in rule_list:
                depth_to_rules.setdefault(node.get_min_depth(), []).append(item_rule)
            ordered_item_rules = [depth_to_rules[depth] for depth in sorted(depth_to_rules.keys())]

        # Assign correct progressive keys to each rule
        for (position, item_rules) in enumerate(ordered_item_rules):
            for item_rule in item_rules:
                keys_to_replace = [
                    item_name for (item_name, amount) in item_rule.items_to_check.items()
                    if (item_name.casefold() == GENERIC_PROGRESSIVE_KEY_NAME and amount == track) or (
                        item_name.casefold().startswith(GENERIC_PROGRESSIVE_KEY_NAME) and
                        item_name.split()[-1] == str(track)
                    )
                ]
                new_items_to_check: dict[str, int] = {}
                for (item_name, amount) in item_rule.items_to_check.items():
                    if item_name in keys_to_replace:
                        new_items_to_check[key_name] = position + 1
                    else:
                        new_items_to_check[item_name] = amount
                item_rule.items_to_check = new_items_to_check
        mission_order.items_to_lock[key_name] = len(ordered_item_rules)

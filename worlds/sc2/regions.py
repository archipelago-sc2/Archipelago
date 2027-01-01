from typing import TYPE_CHECKING, List, Dict, Any, Optional, Literal

from Options import OptionError
from BaseClasses import Location
from .mission_tables import (
    SC2Mission, SC2Campaign, MissionFlag, SC2Race, get_campaign_goal_priority,
    campaign_final_mission_locations, campaign_alt_final_mission_locations,
    lookup_name_to_mission, MissionPools, get_missions_with_any_flags_in_list, campaign_mission_table
)
from .options import (
    RequiredTactics, ShuffleCampaigns,
    TakeOverAIAllies, MissionOrder,
    get_disabled_campaigns, get_disabled_flags, get_enabled_campaigns, get_enabled_races,
    static_mission_orders, dynamic_mission_orders, ExcludeVeryHardMissions,
    TwoStartPositions, KeyMode, EnableMissionRaceBalancing, EnableRaceSwapVariants,
    WarCouncilNerfs, GrantStoryTech
)
from .mission_order.options import CustomMissionOrder
from .mission_order.mission_order import SC2MissionOrder
from .mission_order.nodes import SC2MOGenMissionOrder
from .mission_order.mission_pools import SC2MOGenMissionPools, Difficulty
from .mission_order import generation

if TYPE_CHECKING:
    from . import SC2World
    from .mission_order.types import (
        CampaignPresetDict,
        LayoutPresetDict,
        CampaignDict,
        EntryRulePresetDict,
        EntryRuleDict,
    )


def create_mission_order(world: 'SC2World', location_cache: list[Location]) -> SC2MissionOrder:
    # When a region (mission) is accessible, all its locations are potentially accessible
    # Accessible in this context always means "its access rule evaluates to True"
    # This includes the beat events, which copy the access rules of the victory locations
    # Beat events being added to logical inventory is auto-magic:
    # Event locations contain an event item of (by default) identical name,
    # which Archipelago's generator will consider part of the logical inventory
    # whenever the event location becomes accessible

    # Set up mission pools
    race_swap_pick_one = world.options.enable_race_swap.value in (
        EnableRaceSwapVariants.option_pick_one, EnableRaceSwapVariants.option_pick_one_non_vanilla
    )
    mission_pools = SC2MOGenMissionPools(race_swap_pick_one)
    mission_pools.set_exclusions(get_excluded_missions(world), [])  # TODO set unexcluded
    adjust_mission_pools(world, mission_pools)
    setup_mission_pool_balancing(world, mission_pools)

    mission_order_type = world.options.mission_order.value
    if mission_order_type == MissionOrder.option_custom:
        mission_order_dict = world.options.custom_mission_order.value
    else:
        if mission_order_type in static_mission_orders:
            # Static orders get converted early to curate preset content, so it can be used as-is
            mission_order_dict = create_static_mission_order(world, mission_order_type, mission_pools)
        else:
            mission_order_preset = create_dynamic_mission_order(world, mission_order_type, mission_pools)
            mission_order_dict = CustomMissionOrder(mission_order_preset).value
    mission_order = SC2MOGenMissionOrder(world, mission_order_dict)

    # Set up requirements for individual parts of the mission order
    generation.resolve_unlocks(mission_order)

    # Ensure total accessibilty and resolve relative difficulties
    generation.fill_depths(mission_order)
    generation.resolve_difficulties(mission_order)

    # Build the mission order
    region_to_location_data = generation.get_locations_per_region(world)
    # TODO set locked missions
    generation.fill_missions(mission_order, mission_pools, world, [], location_cache, region_to_location_data)
    generation.initialize_hero_presence(world, mission_order)
    generation.set_rules(world, mission_order, region_to_location_data, location_cache)

    # Resolve generic Key requirements now that missions are placed
    generation.resolve_generic_keys(mission_order)
    generation.make_connections(mission_order, world)

    return SC2MissionOrder(mission_order, mission_pools)


def get_excluded_missions(world: 'SC2World') -> set[SC2Mission]:
    mission_order_type = world.options.mission_order.value
    excluded_mission_names = world.options.excluded_missions.value
    disabled_campaigns = get_disabled_campaigns(world)
    disabled_flags = get_disabled_flags(world)

    excluded_missions: set[SC2Mission] = set([lookup_name_to_mission[name] for name in excluded_mission_names])

    # Excluding Very Hard missions depending on options
    if (mission_order_type != MissionOrder.option_vanilla and
        (
            world.options.exclude_very_hard_missions == ExcludeVeryHardMissions.option_true
            or (
                world.options.exclude_very_hard_missions == ExcludeVeryHardMissions.option_default
                and (
                    (
                        mission_order_type in dynamic_mission_orders
                        and world.options.maximum_campaign_size < 20
                    )
                    or mission_order_type == MissionOrder.option_mini_campaign
                )
            )
        )
    ):
        excluded_missions = excluded_missions.union(
            [mission for mission in SC2Mission if
             mission.pool == MissionPools.VERY_HARD and mission.campaign != SC2Campaign.EPILOGUE]
        )
    # Omitting missions with flags we don't want
    if disabled_flags:
        excluded_missions = excluded_missions.union(get_missions_with_any_flags_in_list(disabled_flags))
    # Omitting missions not in enabled campaigns
    for campaign in disabled_campaigns:
        excluded_missions = excluded_missions.union(campaign_mission_table[campaign])

    # Limiting the number of no-build missions
    excluded_missions = excluded_missions.union(get_excluded_no_build_missions(world, excluded_missions))

    # Exclusions for race_swap: pick_one are handled during mission order generation

    return excluded_missions


def get_excluded_no_build_missions(world: 'SC2World', already_excluded: set[SC2Mission]) -> set[SC2Mission]:
    """
    Returns the no-build missions to drop so that at most `shuffle_no_build` no-build missions remain.
    """
    if world.options.mission_order.value == MissionOrder.option_vanilla:
        return set()

    if world.excluded_no_build_missions is not None:
        return world.excluded_no_build_missions

    keep_count = world.options.shuffle_no_build.value
    candidates = [
        mission for mission in SC2Mission
        if MissionFlag.NoBuild in mission.flags and mission not in already_excluded
    ]
    excluded: set[SC2Mission] = set()
    if keep_count < len(candidates):
        kept = set(world.random.sample(candidates, keep_count))
        excluded = set(candidates) - kept
    world.excluded_no_build_missions = excluded
    return excluded


def adjust_mission_pools(world: 'SC2World', pools: SC2MOGenMissionPools) -> None:  # noqa: C901
    # Mission pool changes
    mission_order_type = world.options.mission_order.value
    enabled_campaigns = get_enabled_campaigns(world)
    grant_story_tech = world.options.grant_story_tech.value
    grant_story_levels = world.options.grant_story_levels.value
    war_council_nerfs = world.options.war_council_nerfs.value == WarCouncilNerfs.option_true
    assert world.logic
    # General changes for standard tactics
    if world.options.required_tactics.value == RequiredTactics.option_basic:
        pools.move_mission(SC2Mission.SMASH_AND_GRAB, Difficulty.STARTER, Difficulty.EASY)

        if world.options.shuffle_no_build.value < 2:
            # WoL
            pools.move_mission(SC2Mission.ZERO_HOUR, Difficulty.STARTER, Difficulty.EASY)
            pools.move_mission(SC2Mission.EVACUATION, Difficulty.STARTER, Difficulty.EASY)
            pools.move_mission(SC2Mission.EVACUATION_Z, Difficulty.STARTER, Difficulty.EASY)
            pools.move_mission(SC2Mission.EVACUATION_P, Difficulty.STARTER, Difficulty.EASY)
            pools.move_mission(SC2Mission.DEVILS_PLAYGROUND, Difficulty.STARTER, Difficulty.EASY)
            pools.move_mission(SC2Mission.DEVILS_PLAYGROUND_Z, Difficulty.STARTER, Difficulty.EASY)
            pools.move_mission(SC2Mission.DEVILS_PLAYGROUND_P, Difficulty.STARTER, Difficulty.EASY)

            # LotV
            pools.move_mission(SC2Mission.THE_GROWING_SHADOW, Difficulty.STARTER, Difficulty.EASY)

    # Mission-specific adjustments for particular options
    # Cement Prophecy's mission order if it is the only campaign
    if enabled_campaigns == {SC2Campaign.PROPHECY}:
        pools.move_mission(SC2Mission.A_SINISTER_TURN, Difficulty.MEDIUM, Difficulty.EASY)

    # # TODO (Snarky): Make work with Hero Presence
    # # Don't start on Ghost of a Chance if it will require Nova items
    # if (grant_story_tech != GrantStoryTech.option_grant
    #     and not nova_items_granted
    #     and NovaPresenceOptions.GHOST_OF_A_CHANCE in world.options.nova_presence
    # ):
    #     # Using NCO tech for this mission that must be acquired
    #     pools.move_mission(SC2Mission.GHOST_OF_A_CHANCE, Difficulty.STARTER, Difficulty.MEDIUM)

    # Cement Prophecy's mission order if it is the only campaign
    if (enabled_campaigns == {SC2Campaign.PROLOGUE}
        or (mission_order_type in static_mission_orders
            and world.options.shuffle_campaigns.value == ShuffleCampaigns.option_false
        )
    ):
        pools.move_mission(SC2Mission.DARK_WHISPERS, Difficulty.EASY, Difficulty.STARTER)

    if grant_story_tech == GrantStoryTech.option_grant:
        # Additional starter mission if player is granted story tech
        pools.move_mission(SC2Mission.ENEMY_WITHIN, Difficulty.EASY, Difficulty.STARTER)
        pools.move_mission(SC2Mission.ENEMY_WITHIN_T, Difficulty.EASY, Difficulty.STARTER)
        pools.move_mission(SC2Mission.ENEMY_WITHIN_P, Difficulty.EASY, Difficulty.STARTER)
        pools.move_mission(SC2Mission.TEMPLAR_S_RETURN, Difficulty.MEDIUM, Difficulty.STARTER)
    if grant_story_tech == GrantStoryTech.option_grant:
        # Additional starter mission if player is granted story tech, or Nova only appears in no-builds
        pools.move_mission(SC2Mission.THE_ESCAPE, Difficulty.MEDIUM, Difficulty.STARTER)
        pools.move_mission(SC2Mission.IN_THE_ENEMY_S_SHADOW, Difficulty.MEDIUM, Difficulty.STARTER)
    if (
        world.options.required_tactics.value < RequiredTactics.option_chaos
        and ((enabled_campaigns - {SC2Campaign.EPILOGUE}) == {SC2Campaign.NCO})
    ):
        # NCO-only will always start with a no-build
        # Note(mm): Moving these to starter instead of easy breaks mini_campaign generation
        # As the campaign is short enough it starts at easy, and if there are no eay missions it will
        # fallback to Medium before Starter
        pools.move_mission(SC2Mission.THE_ESCAPE, Difficulty.MEDIUM, Difficulty.EASY)
        pools.move_mission(SC2Mission.IN_THE_ENEMY_S_SHADOW, Difficulty.MEDIUM, Difficulty.EASY)
    if not war_council_nerfs or grant_story_tech == GrantStoryTech.option_grant:
        pools.move_mission(SC2Mission.TEMPLAR_S_RETURN, Difficulty.MEDIUM, Difficulty.STARTER)
    if grant_story_tech == GrantStoryTech.option_grant and grant_story_levels:
        # The player has, all the stuff he needs, provided under these settings
        pools.move_mission(SC2Mission.SUPREME, Difficulty.MEDIUM, Difficulty.STARTER)
        pools.move_mission(SC2Mission.THE_INFINITE_CYCLE, Difficulty.HARD, Difficulty.STARTER)
        pools.move_mission(SC2Mission.CONVICTION, Difficulty.MEDIUM, Difficulty.STARTER)
    # if  (grant_story_tech != GrantStoryTech.option_grant and not nova_items_granted
    #     and NovaPresenceOptions.GHOST_OF_A_CHANCE in world.options.nova_presence):
    #     # Using NCO tech for this mission that must be acquired
    #     pools.move_mission(SC2Mission.GHOST_OF_A_CHANCE, Difficulty.STARTER, Difficulty.MEDIUM)
    if world.options.take_over_ai_allies.value == TakeOverAIAllies.option_true:
        pools.move_mission(SC2Mission.HARBINGER_OF_OBLIVION, Difficulty.MEDIUM, Difficulty.STARTER)

    # Final pool size adjustments
    if pools.get_pool_size(Difficulty.STARTER) < 2:
        pools.move_mission(SC2Mission.HARVEST_OF_SCREAMS, Difficulty.EASY, Difficulty.STARTER)
        pools.move_mission(SC2Mission.DOMINATION, Difficulty.EASY, Difficulty.STARTER)
        pools.move_mission(SC2Mission.DOMINATION_T, Difficulty.EASY, Difficulty.STARTER)
        pools.move_mission(SC2Mission.DOMINATION_P, Difficulty.EASY, Difficulty.STARTER)
    if pools.get_pool_size(Difficulty.STARTER) + pools.get_pool_size(Difficulty.EASY) < 2:
        # Flashpoint needs just a few items at start but competent comp at the end
        pools.move_mission(SC2Mission.FLASHPOINT, Difficulty.HARD, Difficulty.EASY)


def setup_mission_pool_balancing(world: 'SC2World', pools: SC2MOGenMissionPools) -> None:
    race_mission_balance = world.options.mission_race_balancing.value
    flag_ratios: Dict[MissionFlag, int] = {}
    flag_weights: Dict[MissionFlag, int] = {}
    if race_mission_balance == EnableMissionRaceBalancing.option_semi_balanced:
        flag_weights = {MissionFlag.Terran: 1, MissionFlag.Zerg: 1, MissionFlag.Protoss: 1}
    elif race_mission_balance == EnableMissionRaceBalancing.option_fully_balanced:
        flag_ratios = {MissionFlag.Terran: 1, MissionFlag.Zerg: 1, MissionFlag.Protoss: 1}
    pools.set_flag_balances(flag_ratios, flag_weights)


def create_static_mission_order(
    world: 'SC2World', mission_order_type: int, mission_pools: SC2MOGenMissionPools
) -> dict[str, 'CampaignDict']:
    mission_order_spec: dict[str, 'CampaignPresetDict'] = {}

    enabled_campaigns = get_enabled_campaigns(world)
    missions: Literal["vanilla", "random", "vanilla_shuffled"]
    if mission_order_type == MissionOrder.option_vanilla:
        missions = "vanilla"
    elif world.options.shuffle_campaigns.value == ShuffleCampaigns.option_true:
        missions = "random"
    else:
        missions = "vanilla_shuffled"

    if world.options.enable_race_swap.value == EnableRaceSwapVariants.option_disabled:
        shuffle_raceswaps = False
    else:
        # Picking specific raceswap variants is handled by mission exclusion
        shuffle_raceswaps = True

    key_mode_option = world.options.key_mode.value
    if key_mode_option == KeyMode.option_missions:
        keys = "missions"
    elif key_mode_option == KeyMode.option_questlines:
        keys = "layouts"
    elif key_mode_option == KeyMode.option_progressive_missions:
        keys = "progressive_missions"
    elif key_mode_option == KeyMode.option_progressive_questlines:
        keys = "progressive_layouts"
    elif key_mode_option == KeyMode.option_progressive_per_questline:
        keys = "progressive_per_layout"
    else:
        keys = "none"

    if mission_order_type == MissionOrder.option_mini_campaign:
        prefix = "mini "
    else:
        prefix = ""

    def mission_order_preset(name: str) -> 'CampaignPresetDict':
        return {
            "preset": prefix + name,
            "missions": missions,
            "shuffle_raceswaps": shuffle_raceswaps,
            "keys": keys,
        }

    prophecy_enabled = SC2Campaign.PROPHECY in enabled_campaigns
    wol_enabled = SC2Campaign.WOL in enabled_campaigns
    if wol_enabled:
        mission_order_spec[SC2Campaign.WOL.campaign_name] = mission_order_preset("wol")

    if prophecy_enabled:
        mission_order_spec[SC2Campaign.PROPHECY.campaign_name] = mission_order_preset("prophecy")

    if SC2Campaign.HOTS in enabled_campaigns:
        mission_order_spec[SC2Campaign.HOTS.campaign_name] = mission_order_preset("hots")

    if SC2Campaign.PROLOGUE in enabled_campaigns:
        mission_order_spec[SC2Campaign.PROLOGUE.campaign_name] = mission_order_preset("prologue")

    if SC2Campaign.LOTV in enabled_campaigns:
        mission_order_spec[SC2Campaign.LOTV.campaign_name] = mission_order_preset("lotv")

    if SC2Campaign.EPILOGUE in enabled_campaigns:
        mission_order_spec[SC2Campaign.EPILOGUE.campaign_name] = mission_order_preset("epilogue")
        entry_rules: list['EntryRulePresetDict'] = []
        if SC2Campaign.WOL in enabled_campaigns:
            entry_rules.append({"scope": SC2Campaign.WOL.campaign_name})
        if SC2Campaign.HOTS in enabled_campaigns:
            entry_rules.append({"scope": SC2Campaign.HOTS.campaign_name})
        if SC2Campaign.LOTV in enabled_campaigns:
            entry_rules.append({"scope": SC2Campaign.LOTV.campaign_name})
        mission_order_spec[SC2Campaign.EPILOGUE.campaign_name]["entry_rules"] = entry_rules

    if SC2Campaign.NCO in enabled_campaigns:
        mission_order_spec[SC2Campaign.NCO.campaign_name] = mission_order_preset("nco")

    # Resolve immediately so the layout updates are simpler
    mission_order = CustomMissionOrder(mission_order_spec).value
    del mission_order_spec

    # WoL requirements should count missions from Prophecy if both are enabled,
    # and Prophecy should require a WoL mission.
    # There is a preset that already does this,
    # but special-casing this way is easier to work with for other code.
    if wol_enabled and prophecy_enabled:
        fix_wol_prophecy_entry_rules(mission_order)

    # Vanilla Shuffled is allowed to drop some slots
    if mission_order_type == MissionOrder.option_vanilla_shuffled:
        remove_missions(world, mission_order, mission_pools)

    # Curate final missions and goal campaigns
    force_final_missions(world, mission_order, mission_order_type)

    return mission_order


def fix_wol_prophecy_entry_rules(mission_order: dict[str, 'CampaignDict']) -> None:
    prophecy_name = SC2Campaign.PROPHECY.campaign_name

    # Make the mission count entry rules in WoL also count Prophecy
    def fix_entry_rule(entry_rule: 'EntryRuleDict', local_campaign_scope: str) -> None:
        # This appends Prophecy to any scope that points at the local campaign (WoL)
        if "scope" in entry_rule:
            if entry_rule["scope"] == local_campaign_scope:
                entry_rule["scope"] = [local_campaign_scope, prophecy_name]
            elif isinstance(entry_rule["scope"], list) and local_campaign_scope in entry_rule["scope"]:
                entry_rule["scope"] = entry_rule["scope"] + [prophecy_name]

    for layout_dict in mission_order[SC2Campaign.WOL.campaign_name]["layouts"].values():
        if "entry_rules" in layout_dict:
            for entry_rule in layout_dict["entry_rules"]:
                fix_entry_rule(entry_rule, "..")
        if "missions" in layout_dict:
            for mission_dict in layout_dict["missions"]:
                if "entry_rules" in mission_dict:
                    for entry_rule in mission_dict["entry_rules"]:
                        fix_entry_rule(entry_rule, "../..")

    # Make Prophecy require Artifact's second mission
    mission_order[prophecy_name]["layouts"][prophecy_name]["entry_rules"] = [{
        "scope": [f"{SC2Campaign.WOL.campaign_name}/Artifact/1"],
        "amount": 1,
    }]


def force_final_missions(
    world: 'SC2World', mission_order: dict[str, 'CampaignDict'], mission_order_type: int
) -> None:
    goal_mission: Optional[SC2Mission] = None
    excluded_missions = get_excluded_missions(world)
    enabled_campaigns = get_enabled_campaigns(world)
    raceswap_variants = [mission for mission in SC2Mission if mission.flags & MissionFlag.RaceSwap]
    # Prefer long campaigns over shorter ones and harder missions over easier ones
    goal_priorities = {
        campaign: get_campaign_goal_priority(campaign, excluded_missions)
        for campaign in enabled_campaigns
    }
    goal_level = max(goal_priorities.values())
    candidate_campaigns: List[SC2Campaign] = [
        campaign
        for campaign, goal_priority in goal_priorities.items()
        if goal_priority == goal_level
    ]
    candidate_campaigns.sort(key=lambda it: it.id)

    # Vanilla Shuffled & Mini Campaign get a curated final mission
    if mission_order_type != MissionOrder.option_vanilla:
        for goal_campaign in candidate_campaigns:
            primary_goal = campaign_final_mission_locations[goal_campaign]
            if primary_goal is None or primary_goal.mission in excluded_missions:
                # No primary goal or its mission is excluded
                candidate_missions = list(campaign_alt_final_mission_locations[goal_campaign].keys())
                # Also allow raceswaps of curated final missions, provided they're not excluded
                for candidate_with_raceswaps in candidate_missions:
                    if not candidate_with_raceswaps.flags & MissionFlag.HasRaceSwap:
                        continue
                    raceswap_candidates = [
                        mission
                        for mission in raceswap_variants
                        if mission.map_file == candidate_with_raceswaps.map_file
                    ]
                    candidate_missions.extend(raceswap_candidates)
                candidate_missions = [mission for mission in candidate_missions if mission not in excluded_missions]
                if len(candidate_missions) == 0:
                    raise OptionError(f"There are no valid goal missions for campaign {goal_campaign.campaign_name}. Please exclude fewer missions.")
                goal_mission = world.random.choice(candidate_missions)
            else:
                goal_mission = primary_goal.mission

            # The goal layout for static presets is the layout corresponding to the last key
            goal_layout = list(mission_order[goal_campaign.campaign_name]["layouts"].keys())[-1]
            goal_index = mission_order[goal_campaign.campaign_name]["layouts"][goal_layout]["size"] - 1
            mission_order[goal_campaign.campaign_name]["layouts"][goal_layout]["missions"].append({
                "index": [goal_index],
                "mission_pool": {goal_mission.id}
            })

    # Remove goal status from lower priority campaigns
    for campaign in enabled_campaigns:
        if campaign not in candidate_campaigns:
            mission_order[campaign.campaign_name]["goal"] = False


def remove_missions(
    world: 'SC2World', mission_order: dict[str, 'CampaignDict'], mission_pools: SC2MOGenMissionPools
) -> None:
    enabled_campaigns = get_enabled_campaigns(world)
    removed_counts: dict[SC2Campaign, dict[str, int]] = {}
    for campaign in enabled_campaigns:
        # Count missing missions for each campaign individually
        campaign_size = sum(
            layout["size"]
            for layout in mission_order[campaign.campaign_name]["layouts"].values()
        )
        allowed_missions = mission_pools.count_allowed_missions(campaign)
        removal_count = campaign_size - allowed_missions
        if removal_count > len(removal_priorities[campaign]):
            raise OptionError(f"Too many missions of campaign {campaign.campaign_name} excluded, cannot fill vanilla shuffled mission order.")
        for layout in removal_priorities[campaign][:removal_count]:
            removed_counts.setdefault(campaign, {}).setdefault(layout, 0)
            removed_counts[campaign][layout] += 1
            mission_order[campaign.campaign_name]["layouts"][layout]["size"] -= 1

    # Fix mission indices & nexts
    for (campaign, removed_layouts) in removed_counts.items():
        for (layout, amount) in removed_layouts.items():
            new_size = mission_order[campaign.campaign_name]["layouts"][layout]["size"]
            original_size = new_size + amount
            for removed_idx in range(new_size, original_size):
                for mission in mission_order[campaign.campaign_name]["layouts"][layout]["missions"]:
                    if "index" in mission and removed_idx in mission["index"]:
                        mission["index"].remove(removed_idx)
                    if "next" in mission and removed_idx in mission["next"]:
                        mission["next"].remove(removed_idx)

    # Special cases
    if SC2Campaign.WOL in removed_counts:
        if "Char" in removed_counts[SC2Campaign.WOL]:
            # Remove the first two mission changes that create the branching path
            mission_order[SC2Campaign.WOL.campaign_name]["layouts"]["Char"]["missions"] = mission_order[SC2Campaign.WOL.campaign_name]["layouts"]["Char"]["missions"][2:]
    if SC2Campaign.NCO in removed_counts:
        # Remove the whole last layout if its size is 0
        if removed_counts[SC2Campaign.NCO].get("Mission Pack 3", 0) == 3:
            mission_order[SC2Campaign.NCO.campaign_name]["layouts"].pop("Mission Pack 3")


removal_priorities: Dict[SC2Campaign, List[str]] = {
    SC2Campaign.WOL: [
        "Colonist",
        "Covert",
        "Covert",
        "Char",
        "Rebellion",
        "Artifact",
        "Artifact",
        "Rebellion"
    ],
    SC2Campaign.PROPHECY: [
        "Prophecy",
        "Prophecy"
    ],
    SC2Campaign.HOTS: [
        "Umoja",
        "Kaldir",
        "Char",
        "Zerus",
        "Skygeirr Station"
    ],
    SC2Campaign.PROLOGUE: [
        "Prologue",
    ],
    SC2Campaign.LOTV: [
        "Ulnar",
        "Return to Aiur",
        "Aiur",
        "Tal'darim",
        "Purifier",
        "Shakuras",
        "Korhal"
    ],
    SC2Campaign.EPILOGUE: [
        "Epilogue",
    ],
    SC2Campaign.NCO: [
        "Mission Pack 3",
        "Mission Pack 3",
        "Mission Pack 2",
        "Mission Pack 2",
        "Mission Pack 1",
        "Mission Pack 1",
        "Mission Pack 3"
    ]
}


def make_grid(world: 'SC2World', size: int) -> dict[str, 'LayoutPresetDict']:
    return {
        "grid": {
            "display_name": "",
            "type": "grid",
            "size": size,
            "two_start_positions": world.options.two_start_positions.value == TwoStartPositions.option_true
        }
    }


def make_golden_path(world: 'SC2World', size: int) -> dict[str, 'CampaignPresetDict']:
    key_mode = world.options.key_mode.value
    if key_mode == KeyMode.option_missions:
        keys = "missions"
    elif key_mode == KeyMode.option_questlines:
        keys = "layouts"
    elif key_mode == KeyMode.option_progressive_missions:
        keys = "progressive_missions"
    elif key_mode == KeyMode.option_progressive_questlines:
        keys = "progressive_layouts"
    elif key_mode == KeyMode.option_progressive_per_questline:
        keys = "progressive_per_layout"
    else:
        keys = "none"

    return {
        "golden path": {
            "display_name": "",
            "preset": "golden path",
            "size": size,
            "keys": keys,
            "two_start_positions": world.options.two_start_positions.value == TwoStartPositions.option_true
        }
    }


def make_gauntlet(size: int) -> dict[str, 'LayoutPresetDict']:
    return {
        "gauntlet": {
            "display_name": "",
            "type": "gauntlet",
            "size": size,
        }
    }


def make_blitz(size: int) -> dict[str, 'LayoutPresetDict']:
    return {
        "blitz": {
            "display_name": "",
            "type": "blitz",
            "size": size,
        }
    }


def make_hopscotch(world: 'SC2World', size: int) -> dict[str, 'LayoutPresetDict']:
    return {
        "hopscotch": {
            "display_name": "",
            "type": "hopscotch",
            "size": size,
            "two_start_positions": world.options.two_start_positions.value == TwoStartPositions.option_true
        }
    }


def create_dynamic_mission_order(
    world: 'SC2World', mission_order_type: int, mission_pools: SC2MOGenMissionPools
) -> dict[str, 'CampaignPresetDict'] | dict[str, 'LayoutPresetDict']:
    num_missions = min(mission_pools.get_allowed_mission_count(), world.options.maximum_campaign_size.value)
    num_missions = max(1, num_missions)
    mission_order: dict[str, 'CampaignPresetDict'] | dict[str, 'LayoutPresetDict']
    if mission_order_type == MissionOrder.option_golden_path:
        return make_golden_path(world, num_missions)

    if mission_order_type == MissionOrder.option_grid:
        mission_order = make_grid(world, num_missions)
    elif mission_order_type == MissionOrder.option_gauntlet:
        mission_order = make_gauntlet(num_missions)
    elif mission_order_type == MissionOrder.option_blitz:
        mission_order = make_blitz(num_missions)
    elif mission_order_type == MissionOrder.option_hopscotch:
        mission_order = make_hopscotch(world, num_missions)
    else:
        raise ValueError("Received unknown Mission Order type")

    # Optionally add key requirements
    # This only works for layout types that don't define their own entry rules (which is currently all of them)
    # Golden Path handles Key Mode on its own
    key_mode = world.options.key_mode.value
    if key_mode == KeyMode.option_missions:
        mission_order[list(mission_order.keys())[0]]["missions"] = [
            {"index": "all", "entry_rules": [{"items": {"Key": 1}}]},
            {"index": "entrances", "entry_rules": []}
        ]
    elif key_mode == KeyMode.option_progressive_missions:
        mission_order[list(mission_order.keys())[0]]["missions"] = [
            {"index": "all", "entry_rules": [{"items": {"Progressive Key": 1}}]},
            {"index": "entrances", "entry_rules": []}
        ]
    return mission_order

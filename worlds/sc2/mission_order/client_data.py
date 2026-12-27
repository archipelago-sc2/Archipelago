"""
Houses the data structures representing a mission order in slot data.
Going from the generation-time nodes to the serialized slot data is handled in slot_data_config.py.
"""

from typing import Protocol, TypedDict, NotRequired, Literal, NamedTuple, Any
from dataclasses import dataclass, field

from .entry_rules import RuleClientData, RuleDataDict


@dataclass(slots=True)
class MissionEntryRules:
    mission_rule: RuleClientData
    layout_rule: RuleClientData
    campaign_rule: RuleClientData


@dataclass(slots=True)
class MissionOrderClientData:
    entry_rules: dict[int, RuleClientData] = field(default_factory=dict)
    campaigns: dict[int, 'CampaignClientData'] = field(default_factory=dict)
    missions: list['MissionClientData'] = field(default_factory=list)
    mission_id_to_depth: dict[int, int] = field(default_factory=dict)
    mission_id_to_entry_rules: dict[int, MissionEntryRules] = field(default_factory=dict)
    max_depth: int = 0


class MissionOrderSlotDataDict(TypedDict):
    version: int
    campaigns: dict[str, 'CampaignSlotDataDict']
    layouts: dict[str, 'LayoutSlotDataDict']
    entry_rules: dict[str, 'RuleDataDict']


class HasEntryRule(Protocol):
    entry_rule: RuleClientData


@dataclass
class CampaignClientData:
    name: str
    entry_rule: RuleClientData
    exits: list[int]
    layouts: list['LayoutClientData']

    @staticmethod
    def legacy(name: str, layouts: list['LayoutClientData']) -> 'CampaignClientData':
        return CampaignClientData(name, RuleClientData.empty(), [], layouts)


class CampaignSlotDataDict(TypedDict):
    name: str
    entry_rule_id: int
    exits: NotRequired[list[int]]


@dataclass
class LayoutClientData:
    name: str
    entry_rule: RuleClientData
    exits: list[int]
    missions: list[list['MissionClientData']]

    @staticmethod
    def legacy(name: str, missions: list[list['MissionClientData']]) -> 'LayoutClientData':
        return LayoutClientData(name, RuleClientData.empty(), [], missions)


class LayoutSlotDataDict(TypedDict):
    name: str
    campaign_id: int
    entry_rule_id: int
    exits: NotRequired[list[int]]
    missions: list[list['MissionSlotDataDict']]


@dataclass
class MissionClientData:
    mission_id: int = -1
    prev_mission_ids: list[int] = field(default_factory=list)
    entry_rule: RuleClientData = field(default_factory=RuleClientData.empty)
    victory_cache_size: int = 0
    min_depth: int = 0

    @staticmethod
    def empty_slot_data() -> 'MissionSlotDataDict':
        return {}

    @staticmethod
    def legacy(mission_id: int, prev_mission_ids: list[int], entry_rule: RuleClientData) -> 'MissionClientData':
        return MissionClientData(mission_id, prev_mission_ids, entry_rule)


class MissionSlotDataDict(TypedDict):
    mission_id: NotRequired[int]
    prev_mission_ids: NotRequired[list[int]]
    entry_rule_id: NotRequired[int]
    victory_cache_size: NotRequired[int]
    min_depth: NotRequired[int]


def parse_slot_data(slot_data: MissionOrderSlotDataDict) -> MissionOrderClientData:
    result = MissionOrderClientData()
    layouts: dict[int, LayoutClientData] = {}
    rule_index_to_child_index: dict[int, list[int]] = {}
    for _entry_rule_id, entry_rule_data in slot_data["entry_rules"].items():
        entry_rule_id = int(_entry_rule_id)
        entry_rule = RuleClientData(
            missions=entry_rule_data.get("missions", []),
            items={int(k): v for k, v in entry_rule_data.get("items", {}).items()},
            amount=entry_rule_data.get("amount", -1),
        )
        if "subrules" in entry_rule_data:
            rule_index_to_child_index[entry_rule_id] = entry_rule_data["subrules"]
        if entry_rule.amount == -1:
            entry_rule.amount = (
                len(entry_rule.missions)
                + len(entry_rule.items)
                + len(entry_rule_data.get("subrules", ()))
            )
        result.entry_rules[entry_rule_id] = entry_rule
    for parent_rule_id, child_rule_ids in rule_index_to_child_index.items():
        result.entry_rules[parent_rule_id].subrules = [
            result.entry_rules[child_id] for child_id in child_rule_ids
        ]
    for campaign_id, campaign_data in slot_data["campaigns"].items():
        entry_rule_id = campaign_data.get("entry_rule_id", -1)
        if entry_rule_id == -1:
            entry_rule = RuleClientData.empty()
        else:
            entry_rule = result.entry_rules[entry_rule_id]
        campaign = CampaignClientData(
            campaign_data["name"],
            entry_rule=entry_rule,
            exits=campaign_data.get("exits", []),
            layouts=[],
        )
        result.campaigns[int(campaign_id)] = campaign
    for layout_id, layout_data in slot_data["layouts"].items():
        entry_rule_id = layout_data.get("entry_rule_id", -1)
        if entry_rule_id == -1:
            entry_rule = RuleClientData.empty()
        else:
            entry_rule = result.entry_rules[entry_rule_id]
        layout = LayoutClientData(
            layout_data["name"],
            entry_rule=entry_rule,
            exits=layout_data.get("exits", []),
            missions=[],
        )
        campaign = result.campaigns[layout_data["campaign_id"]]
        campaign.layouts.append(layout)
        layouts[int(layout_id)] = layout
        for column_data in layout_data["missions"]:
            layout.missions.append([])
            for mission_data in column_data:
                entry_rule_id = mission_data.get("entry_rule_id", -1)
                if entry_rule_id == -1:
                    entry_rule = RuleClientData.empty()
                else:
                    entry_rule = result.entry_rules[entry_rule_id]
                mission = MissionClientData(
                    mission_data.get("mission_id", -1),
                    prev_mission_ids=mission_data.get("prev_mission_ids", []),
                    entry_rule=entry_rule,
                    victory_cache_size=mission_data.get("victory_cache_size", 0),
                    min_depth=mission_data.get("min_depth", 0),
                )
                layout.missions[-1].append(mission)
                if mission.mission_id >= 0:
                    result.missions.append(mission)
    return result


def initialize_mission_order_mappings(data: MissionOrderClientData) -> None:
    for campaign in data.campaigns.values():
        for layout in campaign.layouts:
            for column in layout.missions:
                for mission in column:
                    data.mission_id_to_entry_rules[mission.mission_id] = MissionEntryRules(
                        mission.entry_rule, layout.entry_rule, campaign.entry_rule
                    )
                    data.mission_id_to_depth[mission.mission_id] = mission.min_depth
    if data.mission_id_to_depth:
        data.max_depth = max(data.mission_id_to_depth.values())


# ############################################################################################################
# V4 data
# ############################################################################################################


class V4RuleSlotData(TypedDict, total=False):
    # Subrule
    rule_id: int
    sub_rules: list['V4RuleSlotData']
    amount: int
    # Beat Missions Rule
    mission_ids: list[int]
    visual_reqs: list[str | int]
    # Count Missions Rule
    # mission_ids
    # amount
    # visual_reqs
    # Item rule
    item_ids: dict[int, int]
    # visual_reqs


class V4MissionSlotData(TypedDict, total=False):
    mission_id: int
    prev_mission_ids: list[int]
    entry_rule: V4RuleSlotData
    victory_cache_size: int
    min_depth: int


class V4LayoutSlotData(TypedDict):
    name: str
    entry_rule: V4RuleSlotData
    exits: list[int]
    missions: list[list[V4MissionSlotData]]


class V4CampaignSlotData(TypedDict):
    name: str
    entry_rule: V4RuleSlotData
    exits: list[int]
    layouts: list[V4LayoutSlotData]


def parse_v4_entry_rule(slot_data: V4RuleSlotData, entry_rules: dict[int, RuleClientData]) -> RuleClientData:
    result = RuleClientData()
    for subrule_data in slot_data.get("sub_rules", ()):
        result.subrules.append(parse_v4_entry_rule(subrule_data, entry_rules))
    result.missions.extend(slot_data.get("mission_ids", ()))
    result.items = {int(item_id): item_count for item_id, item_count in slot_data.get("item_ids", {}).items()}
    result.amount = slot_data.get("amount", -1)
    if result.amount == -1:
        result.amount = len(result.subrules) + len(result.missions) + len(result.items)
    entry_rules[len(entry_rules)] = result
    return result


def parse_v4_slot_data(slot_data: list[V4CampaignSlotData]) -> MissionOrderClientData:
    result = MissionOrderClientData()
    for campaign_data in slot_data:
        campaign = CampaignClientData(
            campaign_data["name"],
            entry_rule=parse_v4_entry_rule(campaign_data["entry_rule"], result.entry_rules),
            exits=campaign_data["exits"],
            layouts=[],
        )
        result.campaigns[len(result.campaigns)] = campaign
        for layout_data in campaign_data["layouts"]:
            layout = LayoutClientData(
                layout_data["name"],
                entry_rule=parse_v4_entry_rule(layout_data["entry_rule"], result.entry_rules),
                exits=layout_data["exits"],
                missions=[],
            )
            campaign.layouts.append(layout)
            for column_data in layout_data["missions"]:
                column: list[MissionClientData] = []
                layout.missions.append(column)
                for mission_data in column_data:
                    mission = MissionClientData(
                        mission_data.get("mission_id", -1),
                        prev_mission_ids=mission_data.get("prev_mission_ids", []),
                        victory_cache_size=mission_data.get("victory_cache_size", 0),
                        min_depth=mission_data.get("min_depth", 0),
                    )
                    entry_rule_data = mission_data.get("entry_rule", {})
                    if entry_rule_data:
                        mission.entry_rule = parse_v4_entry_rule(entry_rule_data, result.entry_rules)
                    column.append(mission)
                    if mission.mission_id >= 0:
                        result.missions.append(mission)
    return result


# ############################################################################################################
# V3 data
# ############################################################################################################


from ..mission_tables import (
    SC2Campaign,
    SC2Mission,
    MissionConnection,
    lookup_id_to_campaign,
    lookup_id_to_mission,
)


class MissionInfo(NamedTuple):
    mission: SC2Mission
    required_world: list[MissionConnection | dict[Literal["campaign", "connect_to"], int]]
    category: str
    number: int = 0  # number of worlds need beaten
    completion_critical: bool = False  # missions needed to beat game
    or_requirements: bool = False  # true if the requirements should be or-ed instead of and-ed
    ui_vertical_padding: int = 0   # How many blank padding tiles go above this mission in the launcher


def parse_v3_mission_req_table(slot_req_table: dict[str, dict]) -> MissionOrderClientData:
    first_item = list(slot_req_table.keys())[0]
    if first_item in [str(campaign.id) for campaign in SC2Campaign]:
        # Multi-campaign
        mission_req_table = {}
        for campaign_id in slot_req_table:
            campaign = lookup_id_to_campaign[int(campaign_id)]
            mission_req_table[campaign] = {
                mission: parse_mission_info(mission_info)
                for mission, mission_info in slot_req_table[campaign_id].items()
            }
    else:
        # Old format
        mission_req_table = {
            SC2Campaign.GLOBAL: {
                mission: parse_mission_info(mission_info)
                for mission, mission_info in slot_req_table.items()
            }
        }

    return parse_mission_req_table(mission_req_table)


def parse_mission_info(mission_info: dict[str, Any]) -> MissionInfo:
    if mission_info.get("id") is not None:
        mission_info["mission"] = lookup_id_to_mission[mission_info["id"]]
    elif isinstance(mission_info["mission"], int):
        mission_info["mission"] = lookup_id_to_mission[mission_info["mission"]]

    return MissionInfo(
        **{field: value for field, value in mission_info.items() if field in MissionInfo._fields}
    )


def parse_mission_req_table(
    mission_req_table: dict[SC2Campaign, dict[str, MissionInfo]]
) -> MissionOrderClientData:
    campaigns: list[tuple[int, CampaignClientData]] = []
    for (campaign, campaign_data) in mission_req_table.items():
        if campaign.campaign_name == "Global":
            campaign_name = ""
        else:
            campaign_name = campaign.campaign_name
        categories: dict[str, list[MissionClientData]] = {}
        for mission in campaign_data.values():
            if mission.category not in categories:
                categories[mission.category] = []
            mission_id = mission.mission.id
            sub_rules: list[RuleClientData] = []
            missions: list[int]
            if mission.number:
                amount = mission.number
                missions = [
                    mission.mission.id
                    for mission in mission_req_table[campaign].values()
                ]
                sub_rules.append(RuleClientData(missions=missions, amount=amount))
            prev_missions: list[int] = []
            if len(mission.required_world) > 0:
                missions = []
                for connection in mission.required_world:
                    if isinstance(connection, dict):
                        required_campaign = {}
                        for camp, camp_data in mission_req_table.items():
                            if camp.id == connection["campaign"]:
                                required_campaign = camp_data
                                break
                        required_mission_id = connection["connect_to"]
                    else:
                        required_campaign = mission_req_table[connection.campaign]
                        required_mission_id = connection.connect_to
                    required_mission = list(required_campaign.values())[required_mission_id - 1]
                    missions.append(required_mission.mission.id)
                    if required_mission.category == mission.category:
                        prev_missions.append(required_mission.mission.id)
                if mission.or_requirements:
                    amount = 1
                else:
                    amount = len(missions)
                sub_rules.append(RuleClientData(missions=missions, amount=amount))
            entry_rule = RuleClientData(subrules=sub_rules, amount=len(sub_rules))
            categories[mission.category].append(MissionClientData.legacy(mission_id, prev_missions, entry_rule))

        layouts: list[LayoutClientData] = []
        for (layout, mission_slots) in categories.items():
            if layout.startswith("_"):
                layout_name = ""
            else:
                layout_name = layout
            layouts.append(LayoutClientData.legacy(layout_name, [mission_slots]))
        campaigns.append((campaign.id, CampaignClientData.legacy(campaign_name, layouts)))

    result = MissionOrderClientData(
        campaigns={index: campaign for index, campaign in sorted(campaigns)},
    )

    def register_entry_rule(entry_rule: RuleClientData, entry_rules: dict[int, RuleClientData]) -> None:
        for subrule in entry_rule.subrules:
            register_entry_rule(subrule, entry_rules)
        entry_rules[len(entry_rules)] = entry_rule

    for campaign_client_data in result.campaigns.values():
        register_entry_rule(campaign_client_data.entry_rule, result.entry_rules)
        for layout_client_data in campaign_client_data.layouts:
            register_entry_rule(layout_client_data.entry_rule, result.entry_rules)
            for column in layout_client_data.missions:
                for mission_client_data in column:
                    register_entry_rule(mission_client_data.entry_rule, result.entry_rules)
                    if mission_client_data.mission_id != -1:
                        result.missions.append(mission_client_data)

    return result

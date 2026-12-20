import inspect
from typing import TYPE_CHECKING, Iterable
from collections import Counter
import asyncio
import time
import logging
from dataclasses import dataclass

from BaseClasses import ItemClassification
from NetUtils import JSONMessagePart
from Utils import async_start
from kvui import GameManager, HoverBehavior, ServerToolTip, KivyJSONtoTextParser, LogtoUI
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.tooltip import MDTooltip
from kivy.uix.scrollview import ScrollView
from kivy.properties import StringProperty, BooleanProperty, NumericProperty

from .client import SC2Context, calc_available_nodes, is_mission_available, compute_received_items, STARCRAFT2
from .item.item_descriptions import item_descriptions
from .item.item_annotations import ITEM_NAME_ANNOTATIONS
from .mission_order.entry_rules import RuleData, SubRuleRuleData, ItemRuleData
from .mission_tables import (
    lookup_id_to_mission, campaign_race_exceptions,
    SC2Mission, SC2Race,
)
from . import locations
from .locations import LocationType
from .options import LocationInclusion, MissionOrderScouting
from . import SC2World
from .apclient import setting_types


logger = logging.getLogger("Starcraft2")


def clamp(value: int, min_value: int, max_value: int) -> int:
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value


def convert_button_colour(colour: setting_types.FColour) -> tuple[float, float, float]:
    baseline_colour = 0.345  # the button graphic is grey, with this value in each color channel
    return colour.r / baseline_colour, colour.g / baseline_colour, colour.b / baseline_colour


class HoverableButton(HoverBehavior, Button):
    pass


class MissionButton(HoverableButton, MDTooltip):
    tooltip_text = StringProperty("Test")
    mission_id = NumericProperty(-1)
    is_exit = BooleanProperty(False)
    is_goal = BooleanProperty(False)
    is_dimmed = BooleanProperty(False)
    showing_tooltip = BooleanProperty(False)

    def __init__(self, *args, **kwargs) -> None:
        super(HoverableButton, self).__init__(**kwargs)
        self._tooltip = ServerToolTip(text=self.text, markup=True)
        self._tooltip.padding = [5, 2, 5, 2]

    def on_enter(self) -> None:
        self._tooltip.text = self.tooltip_text

        if self.tooltip_text != "":
            self.display_tooltip()

    def on_leave(self) -> None:
        self.remove_tooltip()

    def display_tooltip(self, *args) -> None:
        self.showing_tooltip = True
        super().display_tooltip(*args)

    def remove_tooltip(self, *args) -> None:
        self.showing_tooltip = False
        super().remove_tooltip(*args)

    @property
    def ctx(self) -> SC2Context:
        return App.get_running_app().ctx

class CampaignScroll(ScrollView):
    border_on = BooleanProperty(False)

class MultiCampaignLayout(GridLayout):
    pass

class DownloadDataWarningMessage(Label):
    pass

class CampaignContainer(GridLayout):
    pass

class LayoutContainer(GridLayout):
    pass

class LayoutContent(GridLayout):
    pass

class CampaignContent(GridLayout):
    pass

class ColumnContent(GridLayout):
    pass

class MissionSearchInput(TextInput):
    pass


@dataclass(slots=True)
class MissionAvailabilityInfo:
    available_missions: set[int]
    available_layouts: dict[int, list[int]]
    available_campaigns: list[int]
    unfinished_missions: set[int]


def calc_unfinished_nodes(ctx: SC2Context) -> MissionAvailabilityInfo:
    unfinished_missions: set[int] = set()

    available_missions, available_layouts, available_campaigns = calc_available_nodes(ctx)

    for mission_id in available_missions:
        objectives = set(ctx.locations_for_mission_id(mission_id))
        if objectives:
            objectives_completed = ctx.checked_locations & objectives
            if len(objectives_completed) < len(objectives):
                unfinished_missions.add(mission_id)
    return MissionAvailabilityInfo(
        set(available_missions),
        available_layouts,
        available_campaigns,
        unfinished_missions,
    )


class SC2JSONtoKivyParser(KivyJSONtoTextParser):
    def _handle_item_name(self, node: JSONMessagePart) -> str:
        item_name = node["text"]
        if self.ctx.slot_info[node["player"]].game != STARCRAFT2 or item_name not in item_descriptions:
            return super()._handle_item_name(node)

        flags = node.get("flags", 0)
        item_types = []
        if flags & ItemClassification.progression:
            item_types.append("progression")
        if flags & ItemClassification.useful:
            item_types.append("useful")
        if flags & ItemClassification.trap:
            item_types.append("trap")
        if not item_types:
            item_types.append("normal")

        # TODO: Some descriptions are too long and get cut off. Is there a general solution or does someone need to manually check every description?
        desc = item_descriptions[item_name].replace(". \n", ".<br>").replace(". ", ".<br>").replace("\n", "<br>")
        annotation = ITEM_NAME_ANNOTATIONS.get(item_name)
        if annotation is not None:
            desc = f"{annotation}<br>{desc}"
        ref = "Item Class: " + ", ".join(item_types) + "<br><br>" + desc
        node.setdefault("refs", []).append(ref)
        return super(KivyJSONtoTextParser, self)._handle_item_name(node)

    def _handle_text(self, node: JSONMessagePart) -> str:
        if node.get("keep_markup", False):
            for ref in node.get("refs", []):
                node["text"] = f"[ref={self.ref_count}|{ref}]{node['text']}[/ref]"
                self.ref_count += 1
            return super(KivyJSONtoTextParser, self)._handle_text(node)
        else:
            return super()._handle_text(node)


class ButtonArena:
    """Craeting kivy buttons is _slow_, so make them before necessary and recycle them."""
    def __init__(self) -> None:
        self.buttons: list[MissionButton] = []
        self.allocated = 0
        self.parents: dict[int, ColumnContent] = {}

    def allocate(self, parent: ColumnContent) -> MissionButton:
        if self.allocated >= len(self.buttons):
            self.create()
        result = self.buttons[self.allocated]
        self.parents[result.arena_id] = parent
        self.allocated += 1
        return result

    def create(self, count: int = 1) -> None:
        for index in range(count):
            new_button = MissionButton()
            new_button.arena_id = len(self.buttons)
            self.buttons.append(new_button)

    async def pre_create_buttons(self, target: int) -> None:
        while len(self.buttons) < target:
            self.create(20)
            await asyncio.sleep(0)

    def reset(self) -> None:
        for index in range(self.allocated):
            self.buttons[index].is_exit = False
            self.buttons[index].is_goal = False
            self.buttons[index].is_dimmed = False
            if self.buttons[index].hovered:
                self.buttons[index].dispatch("on_leave")
                self.buttons[index].hovered = False
            self.parents[self.buttons[index].arena_id].remove_widget(self.buttons[index])
        self.parents.clear()
        self.allocated = 0


class SC2Manager(GameManager):
    base_title = "Archipelago Starcraft 2 Client"

    campaign_panel: MultiCampaignLayout | None = None
    campaign_scroll_panel: CampaignScroll | None = None
    mission_search_input: MissionSearchInput | None = None
    mission_search_tokens: dict[int, list[str]] = {}
    last_checked_locations: set[int] = set()
    last_items_received: list[int] = []
    last_shown_tooltip: int = -1
    last_data_out_of_date = False
    mission_buttons: list[MissionButton] = []
    launching: bool | int = False  # if int -> mission ID
    refresh_from_launching = True
    pending_redraw = True
    first_mission = ""
    ctx: SC2Context

    def __init__(self, ctx: SC2Context) -> None:
        super().__init__(ctx)
        self.json_to_kivy_parser = SC2JSONtoKivyParser(ctx)
        self.minimized = False
        self.button_arena = ButtonArena()
        self.set_colors()
        async_start(self.button_arena.pre_create_buttons(160))

    def on_start(self) -> None:
        window_width = self.ctx.settings.client.window_width
        window_height = self.ctx.settings.client.window_height
        from kivy.core.window import Window
        original_size_x, original_size_y = Window.size
        Window.size = window_width, window_height
        Window.left -= max((window_width - original_size_x) // 2, 0)
        Window.top -= max((window_height - original_size_y) // 2, 0)
        # Add the logging handler manually here instead of using `logging_pairs` to avoid adding 2 unnecessary tabs
        sc2_logger = logging.getLogger("Starcraft2")
        sc2_logger.addHandler(LogtoUI(self.log_panels["All"].on_log))

    def clear_tooltip(self) -> None:
        for button in self.mission_buttons:
            button.remove_tooltip()

    def shown_tooltip(self) -> int:
        for button in self.mission_buttons:
            if button.showing_tooltip:
                return button.mission_id
        return -1

    def build(self):
        container = super().build()

        tab_layout = BoxLayout(orientation='vertical', spacing=dp(4), padding=[dp(6), dp(6), dp(6), 0])

        self.mission_search_input = MissionSearchInput()
        self.mission_search_input.bind(text=self._on_search_text)
        tab_layout.add_widget(self.mission_search_input)

        campaign_scroll = CampaignScroll()
        tab_layout.add_widget(campaign_scroll)

        panel = self.add_client_tab("Starcraft 2 Launcher", tab_layout)
        panel.bind(active=self._on_launcher_tab_active)
        self.campaign_scroll_panel = campaign_scroll
        self.campaign_panel = MultiCampaignLayout()
        campaign_scroll.add_widget(self.campaign_panel)

        Clock.schedule_interval(self.build_mission_table, 0.5)

        return container

    @staticmethod
    def _normalize_for_search(text: str) -> str:
        return "".join(c for c in text.lower() if c.isalnum())

    def _search_query_words(self) -> list[str]:
        if not self.mission_search_input:
            return []
        return [
            word for word in (
                self._normalize_for_search(part) for part in self.mission_search_input.text.split()
            ) if word
        ]

    @staticmethod
    def _query_matches_tokens(query_words: list[str], tokens: list[str]) -> bool:
        return all(any(word in token for token in tokens) for word in query_words)

    def _on_search_text(self, _instance: "MissionSearchInput", _value: str) -> None:
        words = self._search_query_words()
        for button in self.mission_buttons:
            tokens = self.mission_search_tokens.get(button.mission_id, [])
            button.is_dimmed = bool(words) and not self._query_matches_tokens(words, tokens)

    def _on_launcher_tab_active(self, _instance, active: bool) -> None:
        if active and self.mission_search_input is not None:
            # Defer so focus survives the tab transition / click that triggered the switch
            Clock.schedule_once(lambda _dt: self._focus_search_input(), 0.05)

    def _focus_search_input(self) -> None:
        if self.mission_search_input is not None:
            self.mission_search_input.focus = True


    def build_mission_table(self, dt) -> None:
        start_time = time.perf_counter()
        if self.launching:
            assert self.campaign_panel is not None
            self.refresh_from_launching = False

            self.campaign_panel.clear_widgets()
            self.campaign_panel.add_widget(Label(
                text="Launching Mission: " + lookup_id_to_mission[self.launching].mission_name
            ))
            if self.ctx.ui:
                self.ctx.ui.clear_tooltip()
            return

        sorted_items_received = sorted([item.item for item in self.ctx.items_received])
        shown_tooltip = self.shown_tooltip()
        hovering_tooltip = (
            self.last_shown_tooltip != -1
            and self.last_shown_tooltip == shown_tooltip
        )
        data_changed = (
            self.last_checked_locations != self.ctx.checked_locations
            or self.last_items_received != sorted_items_received
        )
        needs_redraw = (
            data_changed
            and not hovering_tooltip
            or not self.refresh_from_launching
            or self.last_data_out_of_date != self.ctx.data_out_of_date
            or self.pending_redraw
        )
        self.last_shown_tooltip = shown_tooltip
        if not needs_redraw:
            return

        assert self.campaign_panel is not None
        self.refresh_from_launching = True

        self.clear_tooltip()
        self.campaign_panel.clear_widgets()
        if self.ctx.data_out_of_date:
            self.campaign_panel.add_widget(Label(text="", padding=[0, 5, 0, 5]))
            warning_label = DownloadDataWarningMessage(
                text="Map/Mod data is out of date. Run /download_data in the client",
                padding=[0, 25, 0, 25],
            )
            self.campaign_scroll_panel.border_on = True
            self.campaign_panel.add_widget(warning_label)
        else:
            self.campaign_scroll_panel.border_on = False
        self.last_data_out_of_date = self.ctx.data_out_of_date
        if len(self.ctx.custom_mission_order) == 0:
            self.campaign_panel.add_widget(Label(text="Connect to a world to see a mission layout here."))
            logger.debug(f"UI: Early exit took {time.perf_counter() - start_time}")
            return

        self.last_checked_locations = self.ctx.checked_locations.copy()
        self.last_items_received = sorted_items_received
        self.pending_redraw = False

        self.mission_buttons.clear()
        self.button_arena.reset()
        search_words = self._search_query_words()

        availability_info = calc_unfinished_nodes(self.ctx)

        # The MultiCampaignLayout widget needs a default height of 15 (set in the .kv) to display the above Labels correctly
        multi_campaign_layout_height = 15

        # Fetching IDs of all the locations with hints
        self.hints_to_highlight = []
        hints = self.ctx.stored_data.get(f"_read_hints_{self.ctx.team}_{self.ctx.slot}")
        if hints:
            for hint in hints:
                if hint['finding_player'] == self.ctx.slot and not hint['found']:
                    self.hints_to_highlight.append(hint['location'])

        MISSION_BUTTON_HEIGHT = dp(clamp(self.ctx.settings.client.mission_button_height_pixels, 15, 1000))
        MISSION_BUTTON_PADDING = dp(clamp(self.ctx.settings.client.mission_button_spacing_pixels, 0, 200))
        MISSION_BUTTON_OUTLINE = clamp(self.ctx.settings.client.mission_button_text_outline, 0, 5)
        NO_PADDING = (0, 0, 0, 0,)
        LABEL_PADDING_HEIGHT = 7
        LABEL_HEIGHT = 25
        button_colours = {
            SC2Race.TERRAN: convert_button_colour(self.ctx.settings.client.terran_button_colour),
            SC2Race.ZERG: convert_button_colour(self.ctx.settings.client.zerg_button_colour),
            SC2Race.PROTOSS: convert_button_colour(self.ctx.settings.client.protoss_button_colour),
        }
        for campaign_idx, campaign in enumerate(self.ctx.custom_mission_order):
            longest_column = max(len(col) for layout in campaign.layouts for col in layout.missions)
            campaign_layout_height = (
                LABEL_PADDING_HEIGHT
                + 2 * LABEL_HEIGHT
                + longest_column * (MISSION_BUTTON_HEIGHT + MISSION_BUTTON_PADDING) - MISSION_BUTTON_PADDING
            )
            multi_campaign_layout_height += campaign_layout_height
            campaign_container = CampaignContainer(size_hint_y=None, height=campaign_layout_height)
            campaign_container.add_widget(
                Label(
                    text=campaign.name, size_hint_y=None, height=LABEL_HEIGHT, outline_width=1,
                    padding=[0, LABEL_PADDING_HEIGHT, 0, 0],
                )
            )
            campaign_content = CampaignContent(padding=NO_PADDING)
            for layout_idx, layout in enumerate(campaign.layouts):
                layout_container = LayoutContainer(padding=NO_PADDING)
                layout_container.add_widget(
                    Label(text=layout.name, size_hint_y=None, height=LABEL_HEIGHT, outline_width=1))
                layout_content = LayoutContent(padding=NO_PADDING)

                for column in layout.missions:
                    column_content = ColumnContent(
                        padding=[MISSION_BUTTON_PADDING/2, 0],
                        spacing=[0, MISSION_BUTTON_PADDING],
                    )

                    for mission_data in column:
                        mission_id = mission_data.mission_id

                        # Empty mission slots
                        if mission_id == -1:
                            column_spacer = Label(text='', size_hint_y=None, height=MISSION_BUTTON_HEIGHT)
                            column_content.add_widget(column_spacer)
                            continue

                        mission = lookup_id_to_mission[mission_id]
                        mission_remaining_locations, plando_locations, remaining_count = self.sort_unfinished_locations(mission_id)
                        mission_finished = self.ctx.is_mission_completed(mission_id)
                        is_layout_exit = mission_id in layout.exits and not mission_finished
                        is_campaign_exit = mission_id in campaign.exits and not mission_finished

                        text, tooltip = self.mission_text(
                            self.ctx, mission,
                            layout_idx, is_layout_exit, layout.name,
                            campaign_idx, is_campaign_exit, campaign.name,
                            availability_info,
                            mission_remaining_locations,
                            plando_locations,
                            remaining_count,
                        )

                        mission_button = self.button_arena.allocate(column_content)
                        mission_button.text = text
                        mission_button.size_hint_y = None
                        mission_button.outline_width = MISSION_BUTTON_OUTLINE
                        mission_button.height = MISSION_BUTTON_HEIGHT

                        mission_button.mission_id = mission_id

                        if mission_id in self.ctx.final_mission_ids:
                            mission_button.is_goal = True
                        if is_layout_exit or is_campaign_exit:
                            mission_button.is_exit = True

                        # Mission race colouring
                        mission_race = mission.race
                        if mission_race == SC2Race.ANY:
                            mission_race = mission.campaign.race
                        race = campaign_race_exceptions.get(mission, mission_race)
                        if race in button_colours:
                            mission_button.background_color = button_colours[race]
                        else:
                            mission_button.background_color = (1.0, 1.0, 1.0)

                        # Search
                        search_parts = [
                            mission.mission_name,
                            race.name,
                            mission.campaign.campaign_name,
                            mission.campaign.folder,
                        ]
                        if any(loc in self.hints_to_highlight for loc in self.ctx.locations_for_mission_id(mission_id)):
                            search_parts.append("hint hinted")
                        if self.ctx.mission_order_scouting != MissionOrderScouting.option_none:
                            mission_available = mission_id in availability_info.available_missions
                            campaign_locked = campaign_idx not in availability_info.available_campaigns
                            layout_locked = layout_idx not in availability_info.available_layouts[campaign_idx]
                            if self.is_scoutable(mission_remaining_locations, mission_available, layout_locked, campaign_locked):
                                categories: set[str] = set()
                                for _, location_name, _ in mission_remaining_locations:
                                    categories.update(self._scout_search_categories(location_name))
                                search_parts.extend(categories)
                        tokens = [
                            self._normalize_for_search(word)
                            for part in search_parts for word in part.split()
                        ]
                        tokens = [t for t in tokens if t]
                        self.mission_search_tokens[mission_id] = tokens
                        mission_button.tooltip_text = tooltip
                        if search_words and not self._query_matches_tokens(search_words, tokens):
                            mission_button.is_dimmed = True
                        mission_button.bind(on_press=self.mission_callback)
                        self.mission_buttons.append(mission_button)
                        column_content.add_widget(mission_button)

                    # layout_panel.add_widget(Label(text=""))
                    layout_content.add_widget(column_content)
                layout_container.add_widget(layout_content)
                campaign_content.add_widget(layout_container)
            campaign_container.add_widget(campaign_content)
            self.campaign_panel.add_widget(campaign_container)
        self.campaign_panel.height = multi_campaign_layout_height

        # For some reason the AP HoverBehavior won't send an enter event if a button spawns under the cursor,
        # so manually send an enter event if a button is hovered immediately
        for button in self.mission_buttons:
            if button.hovered:
                button.dispatch("on_enter")
                break
        logger.debug(f"UI: full redraw took {time.perf_counter() - start_time}")

    def mission_text(
        self, ctx: SC2Context, mission: SC2Mission,
        layout_id: int, is_layout_exit: bool, layout_name: str,
        campaign_id: int, is_campaign_exit: bool, campaign_name: str,
        availability_info: MissionAvailabilityInfo,
        mission_remaining_locations: list[tuple[LocationType, str, int]],
        plando_locations: list[str],
        remaining_location_count: int,
    ) -> tuple[str, str]:
        COLOR_MISSION_AVAILABLE = setting_types.hex_colour(ctx.settings.client.mission_available_text_colour)
        COLOR_MISSION_CLEARED = setting_types.hex_colour(ctx.settings.client.mission_cleared_text_colour)
        COLOR_MISSION_LOCKED = setting_types.hex_colour(ctx.settings.client.mission_locked_text_colour)
        COLOR_MISSION_FINAL = setting_types.hex_colour(ctx.settings.client.mission_final_text_colour)
        COLOR_MISSION_FINAL_LOCKED = setting_types.hex_colour(ctx.settings.client.mission_final_locked_text_colour)
        COLOR_FINAL_MISSION_REMINDER = "FF5151" # light red
        COLOR_VICTORY_LOCATION = "FFC156" # gold
        COLOR_TOOLTIP_DONE = "51FF51" # light green
        COLOR_TOOLTIP_NOT_DONE = "FF5151" # light red

        text = mission.mission_name
        tooltip = ""
        remaining_goal_missions_locations_by_mission = [
            mission_locations for mission_locations, _, _ in [
                self.sort_unfinished_locations(final_mission_id)
                for final_mission_id in self.ctx.final_mission_ids
            ]
        ]
        remaining_goal_victory_locations = [
            location for mission_locations
            in remaining_goal_missions_locations_by_mission
            for location in mission_locations
            if location[0] == LocationType.VICTORY
        ]
        campaign_locked = campaign_id not in availability_info.available_campaigns
        layout_locked = layout_id not in availability_info.available_layouts[campaign_id]

        # Map has uncollected locations
        if mission.id in availability_info.unfinished_missions:
            text = f"[color={COLOR_MISSION_AVAILABLE}]{text}[/color]"
        elif mission.id in availability_info.available_missions:
            text = f"[color={COLOR_MISSION_CLEARED}]{text}[/color]"
        # Map requirements not met
        else:
            mission_rule, layout_rule, campaign_rule = ctx.mission_id_to_entry_rules[mission.id]
            mission_has_rule = mission_rule.amount > 0
            layout_has_rule = layout_rule.amount > 0
            extra_reqs = False
            if campaign_locked:
                text = f"[color={COLOR_MISSION_LOCKED}]{text}[/color]"
                tooltip += "To unlock this campaign, "
                shown_rule = campaign_rule
                extra_reqs = layout_has_rule or mission_has_rule
            elif layout_locked:
                text = f"[color={COLOR_MISSION_LOCKED}]{text}[/color]"
                tooltip += "To unlock this questline, "
                shown_rule = layout_rule
                extra_reqs = mission_has_rule
            else:
                text = f"[color={COLOR_MISSION_LOCKED}]{text}[/color]"
                tooltip += "To unlock this mission, "
                shown_rule = mission_rule
            rule_tooltip = shown_rule.tooltip(0, lookup_id_to_mission, COLOR_TOOLTIP_DONE, COLOR_TOOLTIP_NOT_DONE)
            tooltip += rule_tooltip.replace(rule_tooltip[0], rule_tooltip[0].lower(), 1)
            extra_word = "are"
            if shown_rule.shows_single_rule():
                extra_word = "is"
                tooltip += "."
            if extra_reqs:
                tooltip += f"\nThis mission has additional requirements\nthat will be shown once the above {extra_word} met."

        # Mark exit missions
        exit_for: str = ""
        if is_layout_exit:
            exit_for += layout_name if layout_name else "this questline"
        if is_campaign_exit:
            if exit_for:
                exit_for += " and "
            exit_for += campaign_name if campaign_name else "this campaign"
        if exit_for:
            if tooltip:
                tooltip += "\n\n"
            tooltip += f"Required to beat {exit_for}"

        # Mark goal missions
        if mission.id in self.ctx.final_mission_ids:
            if mission.id in availability_info.available_missions:
                text = f"[color={COLOR_MISSION_FINAL}]{mission.mission_name}[/color]"
            else:
                text = f"[color={COLOR_MISSION_FINAL_LOCKED}]{mission.mission_name}[/color]"
            if tooltip and not exit_for:
                tooltip += "\n\n"
            elif exit_for:
                tooltip += "\n"
            if any(location_type == LocationType.VICTORY for (location_type, _, _) in mission_remaining_locations):
                tooltip += f"[color={COLOR_FINAL_MISSION_REMINDER}]Required to beat the world[/color]"
            else:
                if len(remaining_goal_victory_locations) > 0:
                    tooltip += inspect.cleandoc("""
                        This goal mission is already beaten.
                        Beat the remaining goal missions to beat the world.
                        """)
                elif not self.ctx.finished_game:
                    # All goal locations may have been collected. Beat any goal mission to beat the world then.
                    tooltip += inspect.cleandoc("""
                        This is a goal mission.
                        Beat any goal mission to beat the world.
                        """
                    )

        # Populate remaining location list
        if remaining_location_count > 0:
            if tooltip:
                tooltip += "\n\n"
            tooltip += f"[b][color={COLOR_MISSION_AVAILABLE}]Uncollected locations[/color][/b]"
            last_location_type = LocationType.VICTORY
            victory_printed = False

            if self.ctx.mission_order_scouting != MissionOrderScouting.option_none:
                mission_available =  mission.id in availability_info.available_missions
                scoutable = self.is_scoutable(mission_remaining_locations, mission_available, layout_locked, campaign_locked)
            else:
                scoutable = False

            for location_type, location_name, _ in mission_remaining_locations:
                if location_type in (LocationType.VICTORY, LocationType.VICTORY_CACHE) and victory_printed:
                    continue
                if location_type != last_location_type:
                    tooltip += f"\n[color={COLOR_MISSION_AVAILABLE}]{self.get_location_type_title(location_type)}:[/color]"
                    last_location_type = location_type
                if location_type == LocationType.VICTORY or location_type == LocationType.VICTORY_CACHE:
                    remaining_victory_locations = [
                        loc for loc in mission_remaining_locations
                        if loc[0] in (LocationType.VICTORY, LocationType.VICTORY_CACHE)
                    ]
                    victory_count = len(remaining_victory_locations)
                    victory_loc = location_name.split(" Cache", 1)[0].replace(":", f":[color={COLOR_VICTORY_LOCATION}]")
                    if victory_count > 1:
                        victory_loc += f' ({victory_count})'
                    tooltip += f"\n- {victory_loc}[/color]"
                    victory_printed = True
                    scouted_locations = [loc_name for _, loc_name, _ in remaining_victory_locations]
                else:
                    tooltip += f"\n- {location_name}"
                    scouted_locations = [location_name]
                if scoutable:
                    tooltip += self.handle_scout_display(scouted_locations)
            if len(plando_locations) > 0:
                tooltip += "\n[b]Plando:[/b]\n- "
                tooltip += "\n- ".join(plando_locations)

        tooltip = f"[b]{text}[/b]\n" + tooltip

        # If the mission has any hints pointing to a check, add asterisks around the mission name
        if any(tuple(x in self.hints_to_highlight for x in self.ctx.locations_for_mission_id(mission.id))):
            text = "* " + text + " *"

        return text, tooltip

    def mission_callback(self, button: MissionButton) -> None:
        if button.last_touch.button == 'right':
            self.open_mission_menu(button)
            return
        if not self.launching:
            mission_id: int = button.mission_id
            if self.ctx.play_mission(mission_id):
                self.launching = mission_id
                if self.mission_search_input is not None:
                    self.mission_search_input.text = ""
                Clock.schedule_once(self.finish_launching, 5)

    def open_mission_menu(self, button: MissionButton) -> None:
        # Will be assigned later, used to close menu in callbacks
        menu = None
        mission_id = button.mission_id

        def copy_mission_name():
            Clipboard.copy(lookup_id_to_mission[mission_id].mission_name)
            menu.dismiss()

        menu_items = [
            {
                "text": "Copy Mission Name",
                "on_release": copy_mission_name,
            }
        ]
        width_override = None

        hinted_item_ids: Counter[int] = Counter()
        hints = self.ctx.stored_data.get(f"_read_hints_{self.ctx.team}_{self.ctx.slot}")
        if hints:
            for hint in hints:
                if hint['receiving_player'] == self.ctx.slot and not hint['found']:
                    hinted_item_ids[hint['item']] += 1

        if not self.ctx.is_mission_completed(mission_id) and not is_mission_available(self.ctx, mission_id):
            # Uncompleted and inaccessible missions can have items hinted if they're needed
            # The inaccessible restriction is to ensure users don't waste hints on missions that they can already access
            items_needed = self.resolve_items_needed(mission_id)
            received_items = compute_received_items(self.ctx)
            for item_id, amount in items_needed.items():
                # If we have already received or hinted enough of this item, skip it
                if received_items[item_id] + hinted_item_ids[item_id] >= amount:
                    continue
                if width_override is None:
                    width_override = dp(500)
                item_name = self.ctx.item_names.lookup_in_game(item_id)
                label_text = f"Hint Required Item: {item_name}"

                def hint_and_close():
                    self.ctx.command_processor(self.ctx)(f"!hint {item_name}")
                    menu.dismiss()

                menu_items.append({
                    "text": label_text,
                    "on_release": hint_and_close,
                })

        menu = MDDropdownMenu(
            caller=button,
            items=menu_items,
            **({"width": width_override} if width_override else {}),
        )
        menu.open()

    def resolve_items_needed(self, mission_id: int) -> Counter[int]:
        def resolve_rule_to_items(rule: RuleData) -> Counter[int]:
            if isinstance(rule, SubRuleRuleData):
                all_items: Counter[int] = Counter()
                for sub_rule in rule.sub_rules:
                    # Take max of each item across all sub-rules
                    all_items |= resolve_rule_to_items(sub_rule)
                return all_items
            elif isinstance(rule, ItemRuleData):
                return Counter(rule.item_ids)
            else:
                return Counter()

        rules = self.ctx.mission_id_to_entry_rules[mission_id]
        # Take max value of each item across all rules using '|'
        return (resolve_rule_to_items(rules.mission_rule) |
                resolve_rule_to_items(rules.layout_rule) |
                resolve_rule_to_items(rules.campaign_rule))

    def finish_launching(self, dt):
        self.launching = False

    def sort_unfinished_locations(
        self, mission_id: int
    ) -> tuple[list[tuple[LocationType, str, int]], list[str], int]:
        result: list[tuple[LocationType, str, int]] = []
        location_name_to_index: dict[str, int] = {}
        for loc in self.ctx.locations_for_mission_id(mission_id):
            if loc in self.ctx.missing_locations:
                location_name = self.ctx.location_names.lookup_in_game(loc)
                location_name_to_index[location_name] = len(result)
                result.append((
                    locations.location_id_to_type(loc),
                    location_name,
                    loc,
                ))
        count = len(result)

        plando_locations = []
        elements_to_remove: set[tuple[LocationType, str, int]] = set()
        for plando_loc_name in self.ctx.plando_locations:
            if plando_loc_name in location_name_to_index:
                elements_to_remove.add(result[location_name_to_index[plando_loc_name]])
                plando_locations.append(plando_loc_name)
        for element in elements_to_remove:
            result.remove(element)

        return sorted(result), plando_locations, count

    def get_location_type_title(self, location_type: LocationType) -> str:
        if location_type != LocationType.VICTORY_CACHE:
            title = location_type.name.title().replace("_", " ")
        else:
            title = LocationType.VICTORY.name.title()
        if (self.ctx.location_inclusions.get(location_type, LocationInclusion.option_enabled)
            == LocationInclusion.option_filler
        ):
            title += " (Filler)"
        return title

    def is_scoutable(
        self,
        remaining_locations: list[tuple[LocationType, str, int]],
        mission_available: bool,
        layout_locked: bool,
        campaign_locked: bool
    ) -> bool:
        if self.ctx.mission_order_scouting == MissionOrderScouting.option_all:
            return True
        elif self.ctx.mission_order_scouting == MissionOrderScouting.option_campaign and not campaign_locked:
            return True
        elif self.ctx.mission_order_scouting == MissionOrderScouting.option_layout and not layout_locked:
            return True
        elif self.ctx.mission_order_scouting == MissionOrderScouting.option_available and mission_available:
            return True
        elif (
            self.ctx.mission_order_scouting == MissionOrderScouting.option_completed
            and len([
                loc for loc in remaining_locations
                if loc[0] in (LocationType.VICTORY, LocationType.VICTORY_CACHE)
            ]) == 0
        ):
            # Assuming that when a mission is completed, all victory location are removed
            return True
        else:
            return False

    def handle_scout_display(self, location_names: list[str]) -> str:
        if self.ctx.mission_item_classification is None:
            return ""
        result: list[str] = []
        added_classes: set[str] = set()
        for location_name in location_names:
            item_class_key = self.ctx.mission_item_classification.get(location_name)
            if item_class_key is None:
                continue
            item_class_name = self.ctx.item_class_names[item_class_key]
            if item_class_name == "Trap" and not self.ctx.settings.client.scouting_show_traps:
                item_class_name = "Filler"
            if item_class_name in added_classes:
                continue
            added_classes.add(item_class_name)
            item_class_colour = self.ctx.item_class_to_colour[item_class_name]
            result.append(f"[color={item_class_colour}]({item_class_name})[/color]")
        if result:
            return " " + ("".join(result))
        return ""

    def _scout_search_categories(self, location_name: str) -> list[str]:
        if self.ctx.mission_item_classification is None:
            return []
        if " Cache (" in location_name:
            location_name = location_name.split(" Cache")[0]
        classification = self.ctx.mission_item_classification.get(location_name)
        if classification is None:
            return []
        categories: list[str] = []
        if ItemClassification.progression & classification:
            categories.append("progression")
        if ItemClassification.useful & classification:
            categories.append("useful")
        if self.ctx.settings.client.scouting_show_traps and (ItemClassification.trap & classification):
            categories.append("trap")
        return categories or ["filler"]


def start_gui(context: SC2Context):
    context.ui = SC2Manager(context)
    context.ui_task = asyncio.create_task(context.ui.async_run(), name="UI")
    import pkgutil
    data = pkgutil.get_data(SC2World.__module__, "starcraft2.kv").decode()
    Builder.load_string(data)

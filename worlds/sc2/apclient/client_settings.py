"""
Per-client settings the player can modify in the sc2options.toml file
"""
from typing import Literal, get_args, get_origin
import os
from dataclasses import dataclass, field, fields
from logging import Logger

from . import ini_helper
from . import setting_types as st


SETTINGS_FILE_NAME = 'sc2settings.ini'
SETTINGS_FILE_PATH = f'~/Documents/Archipelago/{SETTINGS_FILE_NAME}'


@dataclass(slots=True)
class PathSettings:
    sc2_install_path: str = field(
        default="",
        metadata={"doc": "The path to your sc2 install folder; normally `C:/Program Files (x86)/StarCraft II`."},
    )
    sc2_documents_path: str = field(
        default="",
        metadata={"doc": "The path to your sc2 documents folder; normally `~/Documents/StarCraft II`."},
    )
    wine_path: str = field(
        default="",
        metadata={"doc":
            "Non-Windows. The path to your preferred wine executable; "
            "defaults to WINE environment variable if not set."
        },
    )
    wine_prefix: str = field(
        default="",
        metadata={"doc":
            "Non-Windows. The path to your preferred wine executable; "
            "defaults to WINEPREFIX environment variable if not set."
        },
    )


@dataclass(slots=True)
class ClientSettings:
    window_width: int = 1080
    window_height: int = 720
    scouting_show_traps: bool = False
    terran_button_colour: st.FColour = st.icolour_to_fcolour(st.PRESET_COLOURS["default terran"])
    zerg_button_colour: st.FColour = st.icolour_to_fcolour(st.PRESET_COLOURS["default zerg"])
    protoss_button_colour: st.FColour = st.icolour_to_fcolour(st.PRESET_COLOURS["default protoss"])
    mission_cleared_text_colour: st.IColour = st.PRESET_COLOURS["white"]
    mission_available_text_colour: st.IColour = st.IColour(0x8c, 0xb5, 0xff)
    mission_locked_text_colour: st.IColour = st.IColour(0xa9, 0xa9, 0xa9)
    mission_final_text_colour: st.IColour = st.IColour(0xff, 0xbc, 0x95)
    mission_final_locked_text_colour: st.IColour = st.IColour(0xc0, 0x86, 0x55)
    mission_button_text_outline: int = 1
    mission_button_height_pixels: int = 50
    mission_button_spacing_pixels: int = 6
    max_mission_requirements_to_display: int = field(
        default=10,
        metadata={
            "doc": "If a mission requires more than this many missions in its entry rule, the tooltip will be summarized."
        }
    )


@dataclass(slots=True)
class GameSettings:
    game_difficulty: st.TDifficulty = field(
        default="default",
        metadata={"doc":
            "Overrides the client's difficulty for all slots, unless it's set to 'default'.\n"
            "Possible values: 'casual', 'normal', 'hard', 'brutal', 'default'"
        }
    )
    game_speed: st.TGameSpeed = field(default="default",
        metadata={"doc":
            "Overrides the client's speed for all slots, unless it's set to 'default'.\n"
            "Possible values: 'slower', 'slow', 'normal', 'fast', 'faster', 'default'"
        },
    )
    windowed_mode: Literal["windowed", "borderless", "fullscreen"] = field(default="borderless", metadata={
        "doc": "Possible values: 'windowed', 'borderless', 'fullscreen'",
    })
    disable_forced_camera: bool = True
    skip_cutscenes: bool = True


@dataclass(slots=True)
class BalanceSettings:
    wraith_cost: Literal["vanilla", "modded"] = field(
        default="modded",
        metadata={
            "doc": "Possible values: 'vanilla', 'modded'. 'modded' changes the Wraith baseline gas cost from 150 to 100.",
        }
    )
    wraith_addon_requirement: Literal["vanilla", "modded"] = field(
        default="modded",
        metadata={
            "doc": "Possible values: 'vanilla', 'modded'. 'modded' changes the Wraith to no longer require a tech lab.",
        }
    )
    predator_health: Literal["vanilla", "modded"] = field(
        default="modded",
        metadata={
            "doc": "Possible values: 'vanilla', 'modded'. 'modded' increases Predator baseline health by 60.",
        }
    )
    swarm_queen_creep_tumor_cost: Literal["energy", "cooldown"] = field(
        default="cooldown",
        metadata={
            "doc": "Possible values: 'energy', 'cooldown'. 'energy' changes the Swarm Queen's Creep Tumors to cost 15 energy and build slower."
        }
    )
    hive_queen_creep_tumor_cost: Literal["energy", "cooldown"] = field(
        default="energy",
        metadata={
            "doc": "Possible values: 'energy', 'cooldown'. 'cooldown' changes the Hive Queen's Creep Tumors to have no energy cost and build faster, but have a 15s cooldown."
        }
    )
    deploy_pylon_cost: Literal["vanilla", "modded"] = field(
        default="modded",
        metadata={
            "doc": "Possible values: 'vanilla', 'modded'. 'modded' lowers the energy cost of Deploy Pylon by 50 and cooldown by half. Warp In Reinforcements is unaffected."
        }
    )


@dataclass(slots=True)
class Sc2ClientSettings:
    paths: PathSettings = field(default_factory=PathSettings)
    client: ClientSettings = field(default_factory=ClientSettings)
    game: GameSettings = field(default_factory=GameSettings)
    balance: BalanceSettings = field(default_factory=BalanceSettings)

    def reset(self) -> None:
        self.paths = PathSettings()
        self.game = GameSettings()
        self.balance = BalanceSettings()


def load_settings(settings: Sc2ClientSettings, logger: Logger) -> None:
    settings_path = os.path.expanduser(SETTINGS_FILE_PATH)
    if not os.path.isfile(settings_path):
        settings.reset()
        return
    raw_settings, _ = ini_helper.ini_read_file(settings_path, logger)
    for heading_field in fields(settings):
        if heading_field.name not in raw_settings:
            continue
        heading_values = getattr(settings, heading_field.name)
        heading_settings = raw_settings[heading_field.name]
        for value_field in fields(heading_values):
            if value_field.name not in heading_settings.fields:
                continue
            value_setting = heading_settings.fields[value_field.name]
            try:
                if value_field.type == bool:
                    expected = "true or false"
                    setattr(heading_values, value_field.name, bool(value_setting.value))
                elif value_field.type == int:
                    expected = "an integer"
                    assert value_setting.value is not None
                    setattr(heading_values, value_field.name, int(value_setting.value))
                elif value_field.type == float:
                    expected = "a number"
                    assert value_setting.value is not None
                    setattr(heading_values, value_field.name, float(value_setting.value))
                elif value_field.type == str:
                    expected = "quoted text"
                    setattr(heading_values, value_field.name, str(value_setting.value))
                elif value_field.type == st.IColour:
                    expected = "a colour"
                    assert isinstance(value_field.default, st.IColour)
                    value: st.IColour | st.FColour
                    error, value = st.parse_colour(value_setting.value, value_field.default)
                    if error:
                        logger.warning(error)
                        raise ValueError()
                    else:
                        setattr(heading_values, value_field.name, value)
                elif value_field.type == st.FColour:
                    expected = "a colour"
                    assert isinstance(value_field.default, st.FColour)
                    error, value = st.parse_float_colour(value_setting.value, value_field.default)
                    if error:
                        logger.warning(error)
                        raise ValueError()
                    else:
                        setattr(heading_values, value_field.name, value)
                elif get_origin(value_field.type) == Literal:
                    possible_values = get_args(value_field.type)
                    assert len(possible_values) >= 2
                    expected = "one of "
                    if len(possible_values) == 2:
                        expected += " or ".join(f"'{possible_value}'" for possible_value in possible_values)
                    else:
                        for possible_value in possible_values[:-1]:
                            expected += f"'{possible_value}', "
                        expected += f"or '{possible_values[-1]}'"
                    user_value = str(value_setting.value).lower()
                    if user_value in possible_values:
                        setattr(heading_values, value_field.name, str(user_value))
                    else:
                        raise ValueError()
                else:
                    logger.error(
                        f"Setting handlers for type {value_field.type} are not implemented, "
                        f"ignoring {heading_field.name}.{value_field.name}"
                    )
            except ValueError:
                logger.warning(
                    f"Error parsing client settings: {heading_field.name}.{value_field.name} "
                    f"(line {value_setting.line_number}) "
                    f"expected {expected}, got '{value_setting.value}'"
                )


def write_settings(settings: Sc2ClientSettings, logger: Logger) -> None:
    # Fetch existing settings and comments
    settings_path = os.path.expanduser(SETTINGS_FILE_PATH)
    if os.path.isfile(settings_path):
        file_settings, trailing_comments = ini_helper.ini_read_file(settings_path, logger)
    else:
        file_settings = {}
        trailing_comments = []
    for heading_field in fields(settings):
        heading_file_value = file_settings.setdefault(heading_field.name, ini_helper.HeadingInfo())
        heading_values = getattr(settings, heading_field.name)
        for value_field in fields(heading_values):
            file_value = heading_file_value.fields.get(value_field.name)
            if file_value is None:
                # Update with docstring comment if the key is not present in the pre-existing file
                file_value = ini_helper.FieldInfo()
                if "doc" in value_field.metadata:
                    file_value.pre_comments = str(value_field.metadata["doc"]).split("\n")
                heading_file_value.fields[value_field.name] = file_value
            current_value = getattr(heading_values, value_field.name)
            if isinstance(current_value, st.IColour):
                current_value = st.print_colour(current_value, prefix="#")
            elif isinstance(current_value, st.FColour):
                current_value = st.print_colour(st.fcolour_to_icolour(current_value), prefix="#")
            elif not isinstance(current_value, (int, bool, float, str)):
                raise NotImplementedError(f"Writer for type {type(current_value)} is not implemented")
            file_value.value = current_value
    ini_helper.ini_write_contents_to_file(settings_path, file_settings, trailing_comments)

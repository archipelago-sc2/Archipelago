"""
Helper functions for converting user-supplied strings into setting types
"""
from typing import Any, Literal, NamedTuple

from . import failable


class TColour(NamedTuple):
    r: float
    g: float
    b: float


TDifficulty = Literal["default", "casual", "normal", "hard", "brutal"]
TGameSpeed = Literal["default", "slower", "slow", "normal", "fast", "faster"]


PRESET_COLOURS = {
    "white": TColour(255/255, 255/255, 255/255),
    "black": TColour(0/255, 0/255, 0/255),
    "bright grey": TColour(180/255, 180/255, 180/255),
    "bright gray": TColour(180/255, 180/255, 180/255),
    "bright red": TColour(216/255, 51/255, 25/255),
    "bright orange": TColour(255/255, 155/255, 50/255),
    "bright yellow": TColour(255/255, 229/255, 76/255),
    "bright green": TColour(43/255, 180/255, 43/255),
    "bright cyan": TColour(51/255, 229/255, 229/255),
    "bright blue": TColour(76/255, 102/255, 255/255),
    "bright purple": TColour(174/255, 53/255, 255/255),
    "bright pink": TColour(225/255, 70/255, 214/255),
    "default terran": TColour(0x15/255, 0x49/255, 0x3b/255),
    "default zerg": TColour(0x57/255, 0x39/255, 0x20/255),
    "default protoss": TColour(0x30/255, 0x3d/255, 0x57/255),
}
for _name, _base_colour in PRESET_COLOURS.copy().items():
    if _name.startswith("bright "):
        _base_name = _name.split(" ")[1]
        PRESET_COLOURS[_base_name] = TColour(_base_colour[0]*0.5, _base_colour[1]*0.5, _base_colour[2]*0.5)
        PRESET_COLOURS[f"dark {_base_name}"] = TColour(_base_colour[0]*0.25, _base_colour[1]*0.25, _base_colour[2]*0.25)
        continue
    if _name == "black":
        continue
    PRESET_COLOURS[f"dark {_name}"] = TColour(_base_colour[0]*0.5, _base_colour[1]*0.5, _base_colour[2]*0.5)
    PRESET_COLOURS[f"bright {_name}"] = TColour(
        min(_base_colour[0]*2, 1.0),
        min(_base_colour[1]*2, 1.0),
        min(_base_colour[2]*2, 1.0),
    )


def parse_colour(colour: Any, default: TColour) -> tuple[str, TColour]:
    if isinstance(colour, int):
        if colour < 0:
            return "Integer colour was negative; expected a value from 0 to 0xffffff", default
        return "", TColour(
            ((colour >> 16) & 0xff) / 255,
            ((colour >> 8) & 0xff) / 255,
            ((colour >> 0) & 0xff) / 255,
        )
    elif colour == "default":
        return "", default
    elif colour in PRESET_COLOURS:
        return "", PRESET_COLOURS[colour]
    elif isinstance(colour, str) and colour and colour[0] == "#":
        content = colour[1:]
        if len(content) == 3 or len(content) == 4:  # Allow but ignore alpha
            stride = 1
            denominator = 15
        elif len(content) == 6 or len(content) == 8:  # Allow but ignore alpha
            stride = 2
            denominator = 255
        else:
            return f"Invalid length of colour string {len(content)}, expected a 3 or 6 hex digits", default
        values: list[int] = []
        for index in range(0, 3 * stride, stride):
            raw_value = content[index:index+stride]
            try:
                values.append(int(raw_value, base=16))
            except ValueError:
                return f"Invalid hex value '{raw_value}' in #{content}", default
        return "", TColour(*(v / denominator for v in values))
    return f"Invalid type {type(colour)}; expected a hex #colourcode or integer or colour name", default


def print_colour(colour: TColour) -> str:
    colour_to_name = {c: name for name, c in PRESET_COLOURS.items()}
    if colour in colour_to_name:
        return colour_to_name[colour]

    def h(number: float) -> str:
        int_value = int(number * 0xff)
        if int_value > 0xff:
            int_value = 0xff
        if int_value < 0:
            int_value = 0
        result = hex(int_value)[2:]
        return f'{result:>02s}'

    return f"#{h(colour.r)}{h(colour.g)}{h(colour.b)}"


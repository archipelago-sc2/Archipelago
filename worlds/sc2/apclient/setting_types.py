"""
Helper functions for converting user-supplied strings into setting types
"""
from typing import Any, Literal, NamedTuple

from . import failable


class FColour(NamedTuple):
    r: float
    g: float
    b: float


class IColour(NamedTuple):
    r: int
    g: int
    b: int


TDifficulty = Literal["default", "casual", "normal", "hard", "brutal"]
TGameSpeed = Literal["default", "slower", "slow", "normal", "fast", "faster"]


PRESET_COLOURS = {
    "white": IColour(255, 255, 255),
    "black": IColour(0, 0, 0),
    "bright grey": IColour(180, 180, 180),
    "bright gray": IColour(180, 180, 180),
    "bright red": IColour(216, 51, 25),
    "bright orange": IColour(255, 155, 50),
    "bright yellow": IColour(255, 229, 76),
    "bright green": IColour(43, 180, 43),
    "bright cyan": IColour(51, 229, 229),
    "bright blue": IColour(76, 102, 255),
    "bright purple": IColour(174, 53, 255),
    "bright pink": IColour(225, 70, 214),
    "default terran": IColour(0x15, 0x49, 0x3b),
    "default zerg": IColour(0x57, 0x39, 0x20),
    "default protoss": IColour(0x30, 0x3d, 0x57),
}
for _name, _base_colour in PRESET_COLOURS.copy().items():
    if _name.startswith("bright "):
        _base_name = _name.split(" ")[1]
        PRESET_COLOURS[_base_name] = IColour(_base_colour[0]//2, _base_colour[1]//2, _base_colour[2]//2)
        PRESET_COLOURS[f"dark {_base_name}"] = IColour(_base_colour[0]//4, _base_colour[1]//4, _base_colour[2]//4)
        continue
    if _name == "black":
        continue
    PRESET_COLOURS[f"dark {_name}"] = IColour(_base_colour[0]//2, _base_colour[1]//2, _base_colour[2]//2)
    if _name != "white":
        PRESET_COLOURS[f"bright {_name}"] = IColour(
            min(_base_colour[0]*2, 0xff),
            min(_base_colour[1]*2, 0xff),
            min(_base_colour[2]*2, 0xff),
        )

def parse_colour(colour: Any, default: IColour) -> tuple[str, IColour]:
    if isinstance(colour, int):
        if colour < 0:
            return "Integer colour was negative; expected a value from 0 to 0xffffff", default
        return "", FColour(
            ((colour >> 16) & 0xff),
            ((colour >> 8) & 0xff),
            ((colour >> 0) & 0xff),
        )
    elif colour == "default":
        return "", default
    elif colour in PRESET_COLOURS:
        return "", PRESET_COLOURS[colour]
    elif isinstance(colour, str) and colour and colour[0] == "#":
        content = colour[1:]
        if len(content) == 3 or len(content) == 4:  # Allow but ignore alpha
            stride = 1
            multiplier = 0x11
        elif len(content) == 6 or len(content) == 8:  # Allow but ignore alpha
            stride = 2
            multiplier = 1
        else:
            return f"Invalid length of colour string {len(content)}, expected a 3 or 6 hex digits", default
        values: list[int] = []
        for index in range(0, 3 * stride, stride):
            raw_value = content[index:index+stride]
            try:
                values.append(int(raw_value, base=16))
            except ValueError:
                return f"Invalid hex value '{raw_value}' in #{content}", default
        return "", IColour(*(v * multiplier for v in values))
    return f"Invalid type {type(colour)}; expected a hex #colourcode or integer or colour name", default


def fcolour_to_icolour(value: FColour) -> IColour:
    return IColour(int(value.r*255), int(value.g*255), int(value.b*255))


def icolour_to_fcolour(value: IColour) -> FColour:
    return FColour(value.r/255, value.g/255, value.b/255)


def parse_float_colour(colour: Any, default: FColour) -> tuple[str, FColour]:
    errors, result = parse_colour(colour, fcolour_to_icolour(default))
    return errors, icolour_to_fcolour(result)


def hex_int(number: int) -> str:
    if number < 0:
        number = 0
    elif number > 0xff:
        number = 0xff
    result = hex(number)[2:]
    return f'{result:>02s}'


def hex_colour(colour: IColour, prefix="") -> str:
    return f"{prefix}{hex_int(colour.r)}{hex_int(colour.g)}{hex_int(colour.b)}"


def print_colour(colour: IColour, prefix="") -> str:
    colour_to_name = {c: name for name, c in PRESET_COLOURS.items()}
    if colour in colour_to_name:
        return colour_to_name[colour]
    return hex_colour(colour, prefix)




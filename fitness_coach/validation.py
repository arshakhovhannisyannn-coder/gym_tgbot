"""Input validation shared by the bot and the web app."""

from __future__ import annotations

from typing import Optional, Union

from fitness_coach.constants import AGE_RANGE, HEIGHT_RANGE_CM, WEIGHT_RANGE_KG

Number = Union[int, float]


class ValidationError(ValueError):
    """Raised when user input is invalid.

    ``message_key`` is a key in ``fitness_coach.i18n.TEXTS`` so each interface
    can show the error in the user's language.
    """

    def __init__(self, message_key: str):
        super().__init__(message_key)
        self.message_key = message_key


def _parse_number(value: Union[str, Number, None]) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(",", ".")
    try:
        number = float(text)
    except ValueError:
        return None
    if number != number or number in (float("inf"), float("-inf")):  # NaN / inf
        return None
    return number


def _in_range(number: Optional[float], bounds: tuple[int, int]) -> bool:
    return number is not None and bounds[0] <= number <= bounds[1]


def parse_age(value: Union[str, Number, None]) -> int:
    number = _parse_number(value)
    if not _in_range(number, AGE_RANGE) or number != int(number):
        raise ValidationError("age_error")
    return int(number)


def parse_height(value: Union[str, Number, None]) -> float:
    number = _parse_number(value)
    if not _in_range(number, HEIGHT_RANGE_CM):
        raise ValidationError("height_error")
    return number


def parse_weight(value: Union[str, Number, None]) -> float:
    number = _parse_number(value)
    if not _in_range(number, WEIGHT_RANGE_KG):
        raise ValidationError("weight_error")
    return number

import pytest

from fitness_coach.validation import ValidationError, parse_age, parse_height, parse_weight


@pytest.mark.parametrize("value, expected", [("25", 25), (" 40 ", 40), (10, 10), (100, 100), ("30.0", 30)])
def test_valid_age(value, expected):
    assert parse_age(value) == expected


@pytest.mark.parametrize("value", ["abc", "", None, "9", "101", "25.5", "-5", "nan", "inf", True])
def test_invalid_age(value):
    with pytest.raises(ValidationError) as info:
        parse_age(value)
    assert info.value.message_key == "age_error"


@pytest.mark.parametrize("value, expected", [("178", 178), ("172,5", 172.5), (100, 100), (250.0, 250)])
def test_valid_height(value, expected):
    assert parse_height(value) == expected


@pytest.mark.parametrize("value", ["99", "251", "tall", None, "1e9"])
def test_invalid_height(value):
    with pytest.raises(ValidationError) as info:
        parse_height(value)
    assert info.value.message_key == "height_error"


@pytest.mark.parametrize("value, expected", [("75", 75), ("72.5", 72.5), (30, 30), ("300", 300)])
def test_valid_weight(value, expected):
    assert parse_weight(value) == expected


@pytest.mark.parametrize("value", ["29", "301", "", "seventy"])
def test_invalid_weight(value):
    with pytest.raises(ValidationError) as info:
        parse_weight(value)
    assert info.value.message_key == "weight_error"

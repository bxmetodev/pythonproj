import pytest

from functions import add, greet, hasDuplicate, hasDuplicateTwo, subtract


@pytest.mark.parametrize(
    "name,expected",
    [
        ("Alice", "Hello, Alice!"),
        ("Bob", "Hello, Bob!"),
        ("", "Hello, !"),
    ],
)
def test_greet(name, expected):
    assert greet(name) == expected


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (5, 3, 8),
        (-2, 7, 5),
        (0, 0, 0),
        (1.5, 2.5, 4.0),
    ],
)
def test_add(a, b, expected):
    assert add(a, b) == expected


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (10, 4, 6),
        (0, 5, -5),
        (-3, -2, -1),
        (5.5, 2.0, 3.5),
    ],
)
def test_subtract(a, b, expected):
    assert subtract(a, b) == expected


@pytest.mark.parametrize(
    "nums,expected",
    [
        ([1, 2, 3, 4], False),
        ([1, 2, 2, 3], True),
        ([5, 5, 5], True),
        ([], False),
        ([42], False),
    ],
)
def test_has_duplicate(nums, expected):
    assert hasDuplicate(nums) == expected


@pytest.mark.parametrize(
    "nums,expected",
    [
        ([1, 2, 3, 4], False),
        ([1, 2, 2, 3], True),
        ([5, 5, 5], True),
        ([], False),
        ([42], False),
    ],
)
def test_has_duplicate_two(nums, expected):
    assert hasDuplicateTwo(nums) == expected

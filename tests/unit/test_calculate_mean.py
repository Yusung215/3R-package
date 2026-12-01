"""Unit tests for the calculate_mean function."""

import pytest

from package_3r.package_3r import calculate_mean


@pytest.mark.parametrize(
    "values, expected",
    [
        ([1, 2], 1.5),
        ([10], 10.0),
        ([0, 0, 3], 1.0),
        ([-5, 0, 5], 0.0),
        ([10, 20, 30, 40, 50], 30.0),
    ],
)
def test_calculate_mean(values, expected):
    """Check the mean for different numerical inputs."""
    assert calculate_mean(values) == pytest.approx(expected)


def test_empty_input_is_rejected():
    """Check that an empty input raises a clear error."""
    with pytest.raises(ValueError, match="must not be empty"):
        calculate_mean([])


def test_mean_accepts_generator():
    """Check that the mean supports generators."""
    values = (x for x in [1, 2, 3])
    assert calculate_mean(values) == pytest.approx(2.0)

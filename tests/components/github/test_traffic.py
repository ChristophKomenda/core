"""Tests for GitHub repository traffic sensors."""

from unittest.mock import AsyncMock, MagicMock

from aiogithubapi import GitHubException
import pytest
from pytest_homeassistant.common import MockConfigEntry

from homeassistant.components.github.sensor import SENSOR_DESCRIPTIONS
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from . import setup_integration

PREFIX = "sensor.octocat_hello_world_"


def mock_traffic_response(count: int, uniques: int) -> MagicMock:
    """Return a mocked traffic response."""
    return MagicMock(data=MagicMock(count=count, uniques=uniques))


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_traffic_sensors(
    hass: HomeAssistant,
    github_client: AsyncMock,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test rolling repository traffic metrics."""
    github_client.repos.traffic.views.side_effect = None
    github_client.repos.traffic.views.return_value = mock_traffic_response(240, 22)
    github_client.repos.traffic.clones.side_effect = None
    github_client.repos.traffic.clones.return_value = mock_traffic_response(300, 105)

    await setup_integration(hass, mock_config_entry)

    expected = {
        "views_14_days": "240",
        "unique_visitors_14_days": "22",
        "clones_14_days": "300",
        "unique_cloners_14_days": "105",
    }

    for suffix, value in expected.items():
        state = hass.states.get(PREFIX + suffix)
        assert state is not None
        assert state.state == value
        assert state.attributes["state_class"] == "measurement"


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_traffic_permission_error(
    hass: HomeAssistant,
    github_client: AsyncMock,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test that unavailable traffic does not affect regular sensors."""
    github_client.repos.traffic.views.side_effect = GitHubException("Forbidden")
    github_client.repos.traffic.clones.side_effect = GitHubException("Forbidden")

    await setup_integration(hass, mock_config_entry)

    for suffix in (
        "views_14_days",
        "unique_visitors_14_days",
        "clones_14_days",
        "unique_cloners_14_days",
    ):
        state = hass.states.get(PREFIX + suffix)
        assert state is not None
        assert state.state == STATE_UNAVAILABLE

    release = hass.states.get(PREFIX + "latest_release")
    assert release is not None
    assert release.state == "v1.0.0"


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_partial_traffic_and_zero_values(
    hass: HomeAssistant,
    github_client: AsyncMock,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test valid zero values and independent endpoint failures."""
    github_client.repos.traffic.views.side_effect = None
    github_client.repos.traffic.views.return_value = mock_traffic_response(0, 0)
    github_client.repos.traffic.clones.side_effect = GitHubException("Forbidden")

    await setup_integration(hass, mock_config_entry)

    views = hass.states.get(PREFIX + "views_14_days")
    visitors = hass.states.get(PREFIX + "unique_visitors_14_days")
    clones = hass.states.get(PREFIX + "clones_14_days")

    assert views is not None
    assert visitors is not None
    assert clones is not None

    assert views.state == "0"
    assert visitors.state == "0"
    assert clones.state == STATE_UNAVAILABLE


def test_traffic_disabled_by_default() -> None:
    """Test that traffic sensors are optional."""
    descriptions = [
        description
        for description in SENSOR_DESCRIPTIONS
        if description.key.startswith("traffic_")
    ]

    assert len(descriptions) == 4
    assert all(
        not description.entity_registry_enabled_default for description in descriptions
    )


async def test_traffic_cache(
    hass: HomeAssistant,
    github_client: AsyncMock,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test that repository refreshes reuse cached traffic data."""
    await setup_integration(hass, mock_config_entry)

    coordinator = next(iter(mock_config_entry.runtime_data.repositories.values()))

    github_client.repos.traffic.views.reset_mock()
    github_client.repos.traffic.clones.reset_mock()

    await coordinator.async_refresh()

    github_client.repos.traffic.views.assert_not_awaited()
    github_client.repos.traffic.clones.assert_not_awaited()


async def test_traffic_cache_expiration(
    hass: HomeAssistant,
    github_client: AsyncMock,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test that expired traffic data is refreshed."""
    await setup_integration(hass, mock_config_entry)

    coordinator = next(iter(mock_config_entry.runtime_data.repositories.values()))

    github_client.repos.traffic.views.reset_mock()
    github_client.repos.traffic.clones.reset_mock()

    coordinator._traffic_updated_at = None

    await coordinator.async_refresh()

    github_client.repos.traffic.views.assert_awaited_once()
    github_client.repos.traffic.clones.assert_awaited_once()

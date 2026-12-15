"""Unit tests for LoraToaCalculator CSS Time-on-Air model (RF-002, RF-007, CA-003)."""

import pytest

from src.core.domain import ScenarioValidationError
from src.core.services import SPEED_OF_LIGHT_M_S, LoraToaCalculator


@pytest.mark.parametrize(
    ("sf", "expected_ns3_pl29_ms", "expected_lorawan104_pl33_ms"),
    [
        (7, 66.816, 71.936),
        (8, 123.392, 133.632),
        (9, 226.304, 246.784),
        (10, 411.648, 452.608),
        (11, 905.216, 987.136),
        (12, 1646.592, 1810.432),
    ],
)
def test_exact_time_on_air_sf7_to_sf12_pl29_and_pl33(
    sf: int,
    expected_ns3_pl29_ms: float,
    expected_lorawan104_pl33_ms: float,
) -> None:
    toa_ns3_s = LoraToaCalculator.time_on_air_s(sf, 20, mac_overhead_bytes=9)
    toa_spec_s = LoraToaCalculator.time_on_air_s(sf, 20, mac_overhead_bytes=13)

    assert toa_ns3_s * 1000.0 == pytest.approx(expected_ns3_pl29_ms, abs=1e-9)
    assert toa_spec_s * 1000.0 == pytest.approx(expected_lorawan104_pl33_ms, abs=1e-9)


def test_low_data_rate_optimization_restricted_to_sf11_sf12_at_125khz() -> None:
    # At 250 kHz, DE=0 even for SF12 (T_sym = 16.384 ms < 16 ms threshold for 250 kHz)
    toa_125 = LoraToaCalculator.time_on_air_s(12, 20, bandwidth_hz=125_000)
    toa_250 = LoraToaCalculator.time_on_air_s(12, 20, bandwidth_hz=250_000)
    # Without DE=1 at 250 kHz, payload symbol count is smaller than 50.25 total symbols
    assert toa_250 < 0.5 * toa_125

    # Implicit header and disabled CRC branches reduce frame duration
    toa_implicit_nocrc = LoraToaCalculator.time_on_air_s(
        7,
        20,
        explicit_header=False,
        crc_enabled=False,
    )
    assert toa_implicit_nocrc < LoraToaCalculator.time_on_air_s(7, 20)


def test_expected_uplink_delay_and_duty_cycle_window() -> None:
    dist_m = 2000.0
    toa_sf7 = LoraToaCalculator.time_on_air_s(7, 20)
    delay_s = LoraToaCalculator.expected_uplink_delay_s(7, 20, dist_m)
    assert delay_s == pytest.approx(toa_sf7 + dist_m / SPEED_OF_LIGHT_M_S, abs=1e-12)

    dc_sf12_s = LoraToaCalculator.duty_cycle_cycle_window_s(
        12,
        20,
        duty_cycle_fraction=0.01,
    )
    assert dc_sf12_s == pytest.approx(164.6592, abs=1e-9)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"spreading_factor": 6, "app_payload_bytes": 20},
        {"spreading_factor": 13, "app_payload_bytes": 20},
        {"spreading_factor": True, "app_payload_bytes": 20},
        {"spreading_factor": 7, "app_payload_bytes": -1},
        {"spreading_factor": 7, "app_payload_bytes": 250, "mac_overhead_bytes": 9},
        {"spreading_factor": 7, "app_payload_bytes": 20, "coding_rate": 5},
        {"spreading_factor": 7, "app_payload_bytes": 20, "bandwidth_hz": 100},
    ],
)
def test_lora_toa_rejects_invalid_parameters(kwargs: dict[str, object]) -> None:
    with pytest.raises(ScenarioValidationError):
        LoraToaCalculator.time_on_air_s(**kwargs)  # type: ignore[arg-type]

    with pytest.raises(ScenarioValidationError):
        LoraToaCalculator.expected_uplink_delay_s(7, 20, -5.0)

    with pytest.raises(ScenarioValidationError):
        LoraToaCalculator.duty_cycle_cycle_window_s(7, 20, duty_cycle_fraction=0.0)

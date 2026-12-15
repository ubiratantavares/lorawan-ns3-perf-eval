"""Analytical LoRa CSS Time-on-Air matching ns-3 LoraPhy::GetTimeOnAir (RNF-007)."""

import math

from src.core.domain.exceptions import ScenarioValidationError
from src.core.domain.value_objects import require_bool, require_float, require_int

SPEED_OF_LIGHT_M_S: float = 299_792_458.0


class LoraToaCalculator:
    """Analytical LoRa CSS Time-on-Air and propagation delay model (RNF-007)."""

    @staticmethod
    def time_on_air_s(
        spreading_factor: int,
        app_payload_bytes: int,
        *,
        mac_overhead_bytes: int = 9,
        bandwidth_hz: int = 125_000,
        coding_rate: int = 1,
        preamble_symbols: int = 8,
        explicit_header: bool = True,
        crc_enabled: bool = True,
    ) -> float:
        """Compute exact SX1272 / ns-3 LoraPhy::GetTimeOnAir frame duration in seconds.

        In lorawan 0.3.7 (end-device-lorawan-mac.cc), EndDeviceLorawanMac serializes
        1 B LorawanMacHeader + 8 B LoraFrameHeader (9 B total without FOpts) and omits
        the 4 B MIC (/// TODO: Add MIC), yielding PL = app_payload_bytes + 9 by default.
        Full LoRaWAN 1.0.4 frames use mac_overhead_bytes = 13.
        """
        sf = require_int(spreading_factor, "spreading_factor", minimum=7, maximum=12)
        app_bytes = require_int(
            app_payload_bytes,
            "app_payload_bytes",
            minimum=0,
            maximum=255,
        )
        overhead = require_int(
            mac_overhead_bytes,
            "mac_overhead_bytes",
            minimum=0,
            maximum=255,
        )
        phy_payload_len = app_bytes + overhead
        if phy_payload_len > 255:
            raise ScenarioValidationError(
                f"Total PHY payload ({phy_payload_len} B) exceeds 255 B LoRa limit"
            )
        bw = require_int(bandwidth_hz, "bandwidth_hz", minimum=7_800, maximum=500_000)
        cr = require_int(coding_rate, "coding_rate", minimum=1, maximum=4)
        n_pre = require_int(preamble_symbols, "preamble_symbols", minimum=1)
        exp_hdr = require_bool(explicit_header, "explicit_header")
        crc = require_bool(crc_enabled, "crc_enabled")

        t_sym = float(2**sf) / float(bw)
        t_preamble = (float(n_pre) + 4.25) * t_sym

        de = 1.0 if (sf >= 11 and bw == 125_000) else 0.0
        h = 0.0 if exp_hdr else 1.0
        crc_bit = 1.0 if crc else 0.0

        num = (
            8.0 * float(phy_payload_len)
            - 4.0 * float(sf)
            + 28.0
            + 16.0 * crc_bit
            - 20.0 * h
        )
        den = 4.0 * (float(sf) - 2.0 * de)
        payload_symb_nb = 8.0 + max(math.ceil(num / den) * (float(cr) + 4.0), 0.0)
        return t_preamble + payload_symb_nb * t_sym

    @classmethod
    def expected_uplink_delay_s(
        cls,
        spreading_factor: int,
        app_payload_bytes: int,
        distance_m: float,
        *,
        mac_overhead_bytes: int = 9,
        bandwidth_hz: int = 125_000,
    ) -> float:
        """Compute non-postponed physical uplink delay ToA(SF, PL) + d / c."""
        dist = require_float(distance_m, "distance_m", minimum=0.0)
        toa_s = cls.time_on_air_s(
            spreading_factor=spreading_factor,
            app_payload_bytes=app_payload_bytes,
            mac_overhead_bytes=mac_overhead_bytes,
            bandwidth_hz=bandwidth_hz,
        )
        return toa_s + (dist / SPEED_OF_LIGHT_M_S)

    @classmethod
    def duty_cycle_cycle_window_s(
        cls,
        spreading_factor: int,
        app_payload_bytes: int,
        *,
        duty_cycle_fraction: float = 0.01,
        mac_overhead_bytes: int = 9,
        bandwidth_hz: int = 125_000,
    ) -> float:
        """Compute sub-band cycle window ToA / duty_cycle_fraction (e.g. 100 * ToA)."""
        dc = require_float(
            duty_cycle_fraction,
            "duty_cycle_fraction",
            exclusive_minimum=0.0,
            maximum=1.0,
        )
        toa_s = cls.time_on_air_s(
            spreading_factor=spreading_factor,
            app_payload_bytes=app_payload_bytes,
            mac_overhead_bytes=mac_overhead_bytes,
            bandwidth_hz=bandwidth_hz,
        )
        return toa_s / dc

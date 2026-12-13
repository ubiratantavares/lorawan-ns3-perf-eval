"""Domain enumerations aligned with contracts CT-001 and CT-003 (DOM-02)."""

from enum import StrEnum


class Region(StrEnum):
    """Supported LoRaWAN regional frequency plans (CT-001)."""

    EU868 = "EU868"


class SfStrategy(StrEnum):
    """Spreading Factor allocation policies (RF-006, CT-001)."""

    RANDOM = "RANDOM"
    DISTANCE = "DISTANCE"
    ADR = "ADR"
    FIXED_SF12 = "FIXED_SF12"


class PacketStatus(StrEnum):
    """Normalized PHY/MAC packet transmission outcomes (RF-004, CT-003)."""

    SUCCESS = "SUCCESS"
    COLLISION = "COLLISION"
    UNDER_SENSITIVITY = "UNDER_SENSITIVITY"
    NO_MORE_RECEIVERS = "NO_MORE_RECEIVERS"
    GW_TX_BUSY = "GW_TX_BUSY"
    DUTY_CYCLE_BLOCKED = "DUTY_CYCLE_BLOCKED"

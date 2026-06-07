from enum import Enum


class ViolationType(str, Enum):
    SHORT_SELLING = "SHORT_SELLING"
    CONCENTRATION_RISK = "CONCENTRATION_RISK"
    DAY_TRADING = "DAY_TRADING"


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"

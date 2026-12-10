"""Constants for the KKT Kolbe Oven integration."""

DOMAIN = "kkt_kolbe_oven"

PLATFORMS = ["switch", "select", "number", "binary_sensor", "sensor", "button"]

CONF_DEVICE_ID = "device_id"
CONF_LOCAL_KEY = "local_key"
CONF_IP_ADDRESS = "ip_address"
CONF_NAME = "name"

DEFAULT_NAME = "KKT Kolbe Backofen"
MANUFACTURER = "KKT Kolbe"
MODEL = "EB8313HC"

# After this many failed status queries in a row the entities become unavailable.
# Single hiccups keep the last known values instead of flapping.
MAX_FAILURES = 3

# Data Points (DPs) - numeric IDs
DP_SWITCH = "105"        # Power on/off (remote start; a start on the control panel does not set it)
DP_MODE = "101"          # Cooking program
DP_TEMPERATURE = "102"   # Target temperature
DP_TIME = "103"          # Timer in minutes
DP_DOOR_STATE = "107"    # Door state: True = open (tested 2026-12-11)
DP_STATUS = "104"        # Status

# Cooking programs (device codes)
COOKING_PROGRAMS = {
    "f1": "Auftauen",
    "f2": "Oberhitze Grill",
    "f3": "Unterhitze",
    "f4": "Unterhitze Umluft",
    "f5": "Umluft",
    "f6": "Ober-/Unterhitze Umluft",
    "f7": "Ober-/Unterhitze",
    "f8": "Oberhitze Grill Umluft",
    "f9": "Grillen",
    "f10": "Erhitzen",
    "f11": "Warmhalten",
    "f12": "Toasten",
}

PROGRAM_TO_CODE = {v: k for k, v in COOKING_PROGRAMS.items()}

# Program set by the start button when no valid program is selected
DEFAULT_PROGRAM = "f6"  # Ober-/Unterhitze Umluft

TEMP_MIN = 0
TEMP_MAX = 250

TIME_MIN = 0
TIME_MAX = 1440  # minutes

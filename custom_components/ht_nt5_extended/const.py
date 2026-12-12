"""Constants for HT-NT5 Extended."""

from datetime import timedelta

DOMAIN = "ht_nt5_extended"
CONF_ENDPOINT = "endpoint"
DEFAULT_ENDPOINT = "http://192.168.1.100:10000/sony"
UPDATE_INTERVAL = timedelta(seconds=10)

GROUP_SOUND = "sound"
GROUP_BLUETOOTH = "bluetooth"
GROUP_POWER = "power"
GROUP_GOOGLECAST = "googlecast"
GROUP_MISC = "misc"

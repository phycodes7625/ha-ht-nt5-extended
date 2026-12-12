# HT-NT5 Extended for Home Assistant

A small local custom integration for the **Sony HT-NT5** soundbar. It works **alongside** Home Assistant's built-in **Sony SongPal** integration, which continues to handle power, volume, source, and sound fields. HT-NT5 Extended exposes extra sound and system settings through Sony's local ScalarWebAPI.

> **Home Assistant:** 2026.12 or newer. **Python dependency:** `python-songpal>=0.16.2` (also used by the built-in SongPal integration).

## Controls

The integration exposes a control only if the connected soundbar reports it:

| Group | Exposed settings |
| --- | --- |
| Sound | Night Mode; Voice; Football Mode; Dual Mono; Subwoofer Level; A/V Sync |
| Bluetooth | Mode; Standby; AAC; LDAC; LDAC Quality |
| System | Quick Start / Network Standby; Remote Start / Wake-on-LAN; Automatic Software Update; Google Cast Share Usage Data |

**Sound Field** is not duplicated because the built-in SongPal entity already exposes it under Sound Mode.

## Install / migrate an existing manual installation

1. **Back up** your current `/config/custom_components/ht_nt5_extended/` directory and your Home Assistant configuration before updating.
2. Add this public repository as a custom **integration** in **Settings → Marketplace → Add from link** (or, on older versions, HACS → Custom repositories). Use `https://github.com/phycodes7625/ha-ht-nt5-extended`.
3. Choose **Download / Install** for the integration. It will update the files under the same `custom_components/ht_nt5_extended/` domain. **Do not remove the configured integration entry**, and do not add a duplicate entry.
4. **Restart Home Assistant** to load the new Python code. Check **Settings → Devices & services → HT-NT5 Extended** and existing entities such as `switch.ht_nt5_night_mode`.
5. Check **Settings → System → Logs** for any new errors. If the update fails, restore the backed-up folder and restart.

**New installations:** after downloading through Marketplace and restarting, go to **Settings → Devices & services → Add Integration → HT-NT5 Extended** and enter your soundbar's local API endpoint, typically `http://<soundbar-ip>:10000/sony`. The example address shown in the setup form is not a discovery result: replace it with the real LAN IP.

The integration is **local only**, polls settings every 10 seconds, and refreshes immediately after changes. It does not add a second SongPal notification WebSocket. The Sony soundbar must be reachable over the local network.

## Compatibility and version notes

- **0.1.2:** Marketplace validation adjustments (manifest metadata, category, repository topics, and licensing); no behavior or entity ID changes.

- **0.1.1:** Renamed an internal Sony setting-group attribute so it no longer conflicts with Home Assistant's core `Entity.group` property, which is scheduled to become strict in 2027.2. The integration domain and entity unique-ID format are unchanged; this should retain existing entities and automations. Also removed installation-specific IPs from published defaults and docs, and added Marketplace metadata.
- **0.1.0:** Original standalone version.

## Source / privacy

This public repository contains integration source code only. **Do not commit** Home Assistant's `.storage/`, configuration backup files, tokens, API keys, passwords, or network-specific settings. GitHub publication makes all committed files visible to everyone.

## Support

Use the repository's GitHub Issues page for integration-specific bugs. For built-in SongPal power/source/volume behavior, check the Home Assistant SongPal integration separately.

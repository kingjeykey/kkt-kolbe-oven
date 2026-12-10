# KKT Kolbe Oven

Home Assistant integration for the **KKT Kolbe EB8313HC** smart oven. It talks to the oven **locally** (Tuya protocol 3.3 via [tinytuya](https://github.com/jasonacox/tinytuya)), so no cloud is needed once it is set up.

*Deutsch weiter unten.*

## Features

The oven shows up as one device with these entities:

| Entity | What it does |
| --- | --- |
| Switch | Turns the oven on and off (remote start) |
| Programm (select) | Cooking program, see the list below |
| Temperatur (number) | Target temperature, 0–250 °C |
| Zeit (number) | Timer in minutes |
| Start (button) | Starts the oven with the selected program and temperature |
| Status (sensor) | `off` / `heating` (German: Aus / Heizt); the attribute `dps` holds all raw data points |
| Tür (binary sensor) | Door open / closed |

Programs: Auftauen, Oberhitze Grill, Unterhitze, Unterhitze Umluft, Umluft, Ober-/Unterhitze Umluft, Ober-/Unterhitze, Oberhitze Grill Umluft, Grillen, Erhitzen, Warmhalten, Toasten.

## Installation

1. In Home Assistant open **Settings → Marketplace** (formerly HACS) → ⋮ → **Custom repositories**.
2. Add `https://github.com/kingjeykey/kkt-kolbe-oven` with the category **Integration**.
3. Install **KKT Kolbe Oven** and restart Home Assistant.
4. **Settings → Devices & services → Add integration → KKT Kolbe Oven.**

Manual install: copy `custom_components/kkt_kolbe_oven` into your `/config/custom_components` folder and restart.

## Setup

You need three values:

- **Device ID** and **Local key** of the oven. You can read them from the Tuya IoT platform or with `python -m tinytuya wizard`.
- **IP address** of the oven. Give it a fixed IP in your router.

IP address and local key can be changed later with **Reconfigure** (for example after pairing the oven again).

## Data points

| DP | Meaning |
| --- | --- |
| 101 | Program (`f1`–`f12`) |
| 102 | Target temperature |
| 103 | Timer (minutes) |
| 104 | Status (always 0 so far) |
| 105 | Power (remote start) |
| 106 | Unknown |
| 107 | Door (`true` = open) |

## Known limits

- A start on the oven's **control panel** is not reported by the oven, so the status only shows `heating` for starts from Home Assistant, the app or a voice assistant.
- The oven does **not report the current temperature**, only the target temperature.

## Voice assistants

The integration has no climate entity. For Alexa, a template switch that runs a script works well, for example "Backofen": on = set program and temperature and turn the oven on, off = turn the oven off.

## Changelog

- **1.4.1** – A new connection for every request. With a persistent connection the door and power state arrived late or not at all.
- **1.4.0** – The oven is no longer a climate entity. New start button, door sensor on by default (DP 107).
- **1.3.x** – Status sensor `off` / `heating`, raw data points as attribute.
- **1.2.0** – Availability handling, reconfigure, diagnostics.

---

## Deutsch

Home-Assistant-Integration für den Backofen **KKT Kolbe EB8313HC**. Sie steuert den Ofen **lokal** im Heimnetz, ohne Cloud.

**Installation:** Einstellungen → Marketplace → ⋮ → Benutzerdefinierte Repositories → `https://github.com/kingjeykey/kkt-kolbe-oven` als **Integration** hinzufügen, installieren, HA neu starten, dann unter Geräte & Dienste „KKT Kolbe Oven“ hinzufügen. Benötigt werden Geräte-ID, Local Key und IP-Adresse des Ofens.

**Entitäten:** Ein/Aus, Programm, Temperatur, Zeit, Start-Taste, Status (Aus/Heizt) und Tür.

**Grenzen:** Ein Start am Bedienfeld wird vom Ofen nicht gemeldet, und der Ofen meldet keine aktuelle Temperatur.

## License

MIT, see [LICENSE](LICENSE).

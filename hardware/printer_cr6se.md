# Bringing a used CR-6 SE up to Bambu A1 level

I printed this robot on a Creality CR-6 SE I bought used. Out of the box every hole came out about 1 mm small, the first layer was a lottery and I spent more time tuning than printing. A Bambu Lab A1 does most of that tuning for you. This is my plan to get the CR-6 SE as close to an A1 as it can get: same print quality, the same calibration workflow, and remote control from a browser.

Honest version first: you can match an A1's **quality and repeatability**. You won't match its **speed** (the CR-6 SE has a heavy bed and a Bowden extruder) or its fully automatic, one-button routine. Before you spend money, add up section 6 and compare it with the price of a used A1.

1. [What the A1 does that the CR-6 SE doesn't](#1-what-the-a1-does-that-the-cr-6-se-doesnt)
2. [Stage 1: safety and identify your printer](#2-stage-1-safety-and-identify-your-printer)
3. [Stage 2: restore the mechanics](#3-stage-2-restore-the-mechanics)
4. [Stage 3: firmware (Marlin community or Klipper)](#4-stage-3-firmware)
5. [Stage 4: machine calibration](#5-stage-4-machine-calibration)
6. [Stage 5: hardware upgrades, in order](#6-stage-5-hardware-upgrades-in-order)
7. [Stage 6: filament calibration (OrcaSlicer)](#7-stage-6-filament-calibration-orcaslicer)
8. [Stage 7: size and fit for the robot parts](#8-stage-7-size-and-fit-for-the-robot-parts)
9. [Troubleshooting](#9-troubleshooting)
10. [Maintenance schedule](#10-maintenance-schedule)
11. [My printer record](#11-my-printer-record)

---

## 1. What the A1 does that the CR-6 SE doesn't

| A1 feature | Stock CR-6 SE | How to get it on the CR-6 SE | Stage |
|---|---|---|---|
| Nozzle probes the bed, no paper test | **Already has it**: a strain gauge in the hotend | Tune the strain gauge trigger, keep the nozzle clean | 4 |
| Automatic bed mesh every print | Mesh from the screen, few points | Klipper `BED_MESH_CALIBRATE` in the start G-code, denser grid | 3, 4 |
| Vibration compensation (input shaping) | No | Klipper + an ADXL345 accelerometer | 3, 4 |
| Flow dynamics (pressure advance) | No (stock firmware) | Linear Advance (community Marlin) or Pressure Advance (Klipper) | 3, 4 |
| Flow rate, temperature, retraction tests built into the slicer | No | OrcaSlicer: same Calibration menu as Bambu Studio, works with any printer | 6 |
| Direct drive, dual-gear extruder | Bowden, single gear, plastic arm | Metal dual-gear extruder (first), direct drive (optional) | 5 |
| All-metal hotend up to 300 °C | PTFE-lined, keep it at 240 °C or below | All-metal hotend kit for the CR-6 SE | 5 |
| Quick hotend swap | No | Spare nozzles (MK-style, M6 thread) + a spare complete hotend | 5 |
| App, camera, remote start | Touchscreen and SD card only | Raspberry Pi with Mainsail or Fluidd, USB camera | 3, 5 |
| Fast printing (A1: up to 500 mm/s) | About 60 mm/s | Klipper + input shaping + pressure advance: expect roughly 2 to 3 times stock, not A1 speeds | 3, 4 |
| Quiet | Fans are the loudest part | Replace worn fans with good ones of the same voltage | 5 |

## 2. Stage 1: safety and identify your printer

| [ ] | Check | Why / how |
|---|---|---|
| [ ] | **Mainboard version** | Decides which firmware file you need. If the printer shipped with firmware v1.4.x or later, it is a v4.5.3 or v1.1 ERA board; otherwise open the electronics cover under the printer and read the label (v4.5.2, v4.5.3 or ERA). [How to identify the board](https://github-wiki-see.page/m/CR6Community/Marlin/wiki/How-To-Identify-the-Motherboard-in-your-CR6-Printer) |
| [ ] | **Board and power supply condition** | Mainboard failures were the most common CR-6 SE complaint. Look for scorched parts or connectors and smell for burning. The power supply voltage switch must match your mains. |
| [ ] | **Bed and hotend cables** | No cracked jackets where they flex. Replace anything chafed before powering on. |
| [ ] | **Z-stop / homing** | The Z-stop optical sensor is known to fail, and then the nozzle drives into the bed. Keep a hand on the power switch for the first few homings. |
| [ ] | **Hotend screws** | Loose hotend screws upset the strain gauge and bed levelling. Tighten them before anything else. |
| [ ] | **Thermistors** | Cold printer: nozzle and bed both read room temperature. |
| [ ] | **Heat test** | Nozzle 220 °C, bed 70 °C: both get there and hold steady. |

## 3. Stage 2: restore the mechanics

A mechanical fault can't be tuned away in firmware. Power off and cold.

| [ ] | Part | Good | Fix |
|---|---|---|---|
| [ ] | Frame screws (uprights to base, top bar) | Nothing moves when you push the gantry | Tighten. Check the gantry is square to the bed |
| [ ] | Wheels (print head, X gantry, bed) | Each wheel turns with a little drag; no wobble or flat spots | Turn the eccentric nut until the wheel just stops slipping. Replace flat-spotted wheels |
| [ ] | X and Y belts | Tight, even, no fraying, all teeth | Re-tension. Replace a belt with missing teeth (GT2, 6 mm) |
| [ ] | Z lead screws | Gantry the same height on both sides (measure from the frame) | Turn one lead screw by hand to level the gantry. Clean, thin film of grease |
| [ ] | Z couplers | Screws tight on the motor shafts | Tighten |
| [ ] | **Extruder arm** | No crack near the pivot (the stock plastic arm cracks); filament gripped firmly | Replace it with a metal dual-gear extruder (Stage 5, upgrade 1) |
| [ ] | Bowden tube and couplers | Tube doesn't move in and out on retraction; cut square and pushed fully against the nozzle | Cut 2 mm off square, re-seat; replace worn couplers |
| [ ] | **Nozzle** | A used printer's nozzle is usually worn or partly clogged | Fit a new 0.4 mm nozzle (MK-style, M6). Tighten it hot (about 240 °C), gently |
| [ ] | Fans | Hotend fan always on when hot; part fan spins | Clean the dust; replace noisy or slow fans |
| [ ] | Bed sheet | Flat on the magnet; textured PEI clean | Dish soap and water, then don't touch it |

## 4. Stage 3: firmware

The stock Creality firmware is old and has none of the A1-style calibrations. Two options:

| | **A. CR6 Community firmware (Marlin)** | **B. Klipper** (recommended for "A1 level") |
|---|---|---|
| What you get | Linear Advance, mesh editing on the screen, a mesh validation print, better levelling | Input shaping, pressure advance, dense bed mesh, a web interface (Mainsail or Fluidd), a camera, macros, faster printing |
| What you need | An SD card | A Raspberry Pi (or any small Linux computer) and an SD card; an ADXL345 accelerometer for input shaping |
| Touchscreen | Keeps working | The stock screen doesn't work with Klipper. Use the web interface, or KlipperScreen on a small display |
| Effort | Low: flash and go | Medium: install on the Pi, flash the board, copy and edit a config |
| Links | [CR6Community/Marlin](https://github.com/CR6Community/Marlin) (release 6.1 is the last standalone release) | [Klipper](https://www.klipper3d.org/), configs `printer-creality-cr6se-2020.cfg` (v4.5.2) and `printer-creality-cr6se-2021.cfg` (v4.5.3), in Klipper's `config/` folder. Community setup: [CR6SE_Klipper](https://github.com/apassiou/CR6SE_Klipper) |

**Klipper install in short:**
1. Install a Klipper image with Mainsail or Fluidd (for example MainsailOS) on the Pi's SD card, set up Wi-Fi, and open the Pi's address in a browser.
2. Build the Klipper firmware for the CR-6 SE's board, following the comments at the top of the matching config file. Copy it to the printer's SD card and power on to flash it.
3. Copy the matching config to `printer.cfg`. Use the **2020 file for v4.5.2 and the 2021 file for v4.5.3**: the heater and fan pins differ, so the wrong file won't heat properly.
4. The strain gauge works as both the probe and the Z endstop. Home, then run the calibrations in Stage 4.

Staying on Marlin? The SD card files in `personal/old_print/calibration/gcode/` (PID tuning, e-steps test, cold-pull heat) are for that.

## 5. Stage 4: machine calibration

Do these in order, after Stage 2. Commands are for Klipper; the Marlin version is in brackets.

| # | Calibration | A1 equivalent | How |
|---|---|---|---|
| 1 | **Strain gauge trigger** | Nozzle probing | The probe board has a trimmer. Set it to trigger at about 160 g of nozzle force ([tuning guide](https://support.dremc.com.au/support/solutions/articles/51000437569-cr6-se-pcb-community-edition)). Too sensitive = false triggers; not enough = the nozzle digs in. Always probe with a clean nozzle |
| 2 | **PID, hotend and bed** | Done at the factory | `PID_CALIBRATE HEATER=extruder TARGET=240`, then `HEATER=heater_bed TARGET=80`, then `SAVE_CONFIG` (Marlin: `PID_HOTEND_PETG.gcode`, `PID_BED.gcode`) |
| 3 | **Extruder steps** | Done at the factory | Mark the filament 120 mm above the inlet, extrude 100 mm slowly, and measure what's left. Klipper: new `rotation_distance` = old × actual ÷ 100. (Marlin: `ESTEPS_TEST.gcode`, new = old × 100 ÷ actual) |
| 4 | **Bed mesh** | Auto bed levelling | `BED_MESH_CALIBRATE` with a 7 × 7 grid, add it to the start G-code so it runs every print (or the saved mesh on a warm bed). A mesh range over about 0.3 mm means the bed or gantry needs mechanical work, not more points |
| 5 | **Z offset** | Automatic | `PROBE_CALIBRATE`, paper test once, `SAVE_CONFIG`; then fine-tune live on the first-layer test (0.01 mm steps) |
| 6 | **Input shaping** | Vibration compensation | ADXL345 on the toolhead, then `SHAPER_CALIBRATE`. Mount it on the bed for the Y axis. Without an accelerometer: print a ringing tower and read the frequency off it ([Klipper resonance guide](https://www.klipper3d.org/Resonance_Compensation.html)) |
| 7 | **Pressure advance** | Flow dynamics | After input shaping, per filament: OrcaSlicer's Pressure Advance test, or Klipper's tuning tower. A Bowden extruder needs a much higher value than direct drive (roughly 0.3 to 0.8 vs 0.02 to 0.08); re-tune after converting to direct drive |
| 8 | **Speed limits** | Set by Bambu | Raise `max_accel` step by step to what input shaping recommends for your shaper. Print a test cube at each step and stop when walls or layer lines get worse |

## 6. Stage 5: hardware upgrades, in order

Ranked by value for the money. Do one at a time and recalibrate after each.

| # | Upgrade | What it fixes / A1 feature | Notes |
|---|---|---|---|
| 1 | **Metal dual-gear extruder** | The plastic arm that cracks; slipping filament | Fits in the stock Bowden position; keep the stock motor. Recalibrate extruder steps |
| 2 | **Spare nozzles (0.4 mm, a few) and a spare stock hotend** | Quick recovery from a clog | MK-style M6 nozzles; a complete spare hotend makes a swap fast |
| 3 | **Filament dryer or a dry box** | Stringing, popping, weak PETG | The biggest quality gain for PETG, on any printer |
| 4 | **Raspberry Pi + Klipper** | Web control, input shaping, pressure advance, macros | Any Pi 3B+ or newer, or a spare small Linux PC |
| 5 | **ADXL345 accelerometer** | Measured input shaping | Cheap; can be removed after calibration |
| 6 | **USB camera** | Watching prints remotely, timelapses | Mainsail and Fluidd support it directly |
| 7 | **All-metal hotend kit for the CR-6 SE** | Temperatures above 240 °C, no PTFE wear at the nozzle | Kits made for the CR-6 SE reuse the stock heater and thermistor. The thermistor can stick in the block: push it out with a 2 mm key, don't pull the wires. PLA needs shorter retraction afterwards |
| 8 | **Direct drive** (for example Bondtech LGX Lite or Orbiter on a printed mount) | Better retraction and pressure advance, flexible filaments | Optional. It adds weight to the toolhead the strain gauge sits in, so re-tune the probe trigger and input shaping afterwards. Bondtech publishes CR-6 SE instructions |
| 9 | **Spare textured PEI sheet** | Worn sheet, poor sticking | |
| 10 | **Quiet fans** | Noise | Match the printer's fan voltage |

**Skip:** glass beds (the strain gauge and PEI work fine), random no-name "all-metal" kits that don't name the CR-6 SE, and any upgrade done before Stage 2 is finished.

## 7. Stage 6: filament calibration (OrcaSlicer)

[OrcaSlicer](https://github.com/SoftFever/OrcaSlicer) is based on Bambu Studio and has the same Calibration menu, for any printer. Add the CR-6 SE (Creality), then for each new spool:

0. **Dry it.** PETG: about 4 to 6 h at 65 °C.
1. **Temperature tower:** pick the block with clean bridges and the least stringing, and check layer strength by snapping it. The stock hotend: stay at 240 °C or below.
2. **Pressure advance:** Calibration > Pressure Advance (needs Linear Advance or Klipper).
3. **Flow rate:** coarse, then fine. A result more than about 5 % from 1.00 usually means a partial clog or wet filament: fix that first.
4. **Retraction:** Bowden: start at 5 mm, 40 mm/s, never above 7 mm. Direct drive: 0.5 to 1 mm.
5. **Max volumetric speed:** set the profile about 10 % under where the test fails.
6. Save the filament preset (`PETG brand, CR-6 SE`).

## 8. Stage 7: size and fit for the robot parts

1. **XYZ cube (20 mm):** all sizes within ±0.1 mm. X or Y off: belts first. Only the bottom wider: elephant foot compensation 0.1 to 0.2 mm.
2. **Tolerance gauge:** print [the robot's tolerance gauge](../personal/old_print/tolerance_test/README.md) and test the real rod, LM6UU, #6-32 screw, servo horn and 6807 bearing.
3. **Correct in the slicer:** OrcaSlicer's **X-Y hole compensation** for holes and **X-Y contour compensation** for outside sizes. Change it by about half of the error (it works on the radius) and print the gauge again.
4. Print the parts: PETG, 0.2 mm layers, 4 walls, 25 to 30 % gyroid, textured PEI at 70 to 80 °C, no glue.

## 9. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Nozzle crashes into the bed when homing | Z-stop sensor failed; strain gauge not triggering | Power off. Check the sensor and its cable; re-tune the strain gauge trigger |
| Probing gives random heights | Plastic on the nozzle; loose hotend screws; trigger too sensitive | Clean the nozzle, tighten the hotend, turn the trimmer down a little |
| First layer good on one side, bad on the other | Gantry not level; bed mesh too coarse | Level the gantry with the lead screws; denser mesh; check the bed mesh range |
| Extruder clicks, gaps in walls | Cracked extruder arm; partial clog; too fast for the temperature | Replace the arm with a metal extruder; cold pull; lower speed or raise the temperature |
| Under-extrusion getting worse during a print | PTFE gap at the nozzle (stock hotend) | Cut the tube square and re-seat it against the nozzle |
| Stringing | Wet filament; too hot; retraction too short | Dry it, then temperature tower, then retraction |
| Ringing / ghosting | Loose belts; no input shaping | Re-tension; run input shaping |
| Holes too small | Over-extrusion; no hole compensation | Flow rate, then X-Y hole compensation |
| Layer shift | Belt slipping; wheel too tight; accel too high | Belt tension, eccentric nuts, lower `max_accel` |
| Heater or thermistor error | Loose connector; damaged thermistor wire | Re-seat; replace the thermistor |
| Klipper won't heat after flashing | Wrong config (2020 vs 2021 board) | Use the config that matches your board |

**Cold pull:** heat to 240 °C (PETG) or 220 °C (PLA), push filament through by hand, cool to about 90 °C, pull firmly. Repeat until the tip comes out clean.

## 10. Maintenance schedule

| Interval | Job |
|---|---|
| Every print | Clean plate, clean nozzle before probing, dry filament |
| Weekly / 50 h | Wash the sheet with soap; check the nozzle tip and the PTFE seat |
| Monthly | Wheel tension (eccentric nuts), belt tension, clean the extruder gears |
| Every 3 months | Clean and grease the Z lead screws; check cables and connectors; clean the fans |
| As needed | Nozzle, PTFE tube, PEI sheet, extruder |

## 11. My printer record

| Item | Value |
|---|---|
| Mainboard version | |
| Firmware (stock / community / Klipper) and version | |
| Strain gauge trigger set (date) | |
| PID hotend / bed (values) | |
| Extruder steps / rotation_distance | |
| Bed mesh range (mm) | |
| Input shaper X / Y (type, Hz) | |
| Max accel used | |
| Upgrades fitted (date) | |

| Filament | Temperature | Pressure advance | Flow rate | Retraction | Max flow |
|---|---|---|---|---|---|
| PETG (brand) | | | | | |
| PLA (brand) | | | | | |

| Size check | Expected | Measured |
|---|---|---|
| Cube X / Y / Z | 20.00 mm | |
| ROD hole that presses / slides | | |
| LM6UU hole that presses | | |
| AXLE hole that turns freely | | |
| HORN hole that presses snugly | | |
| X-Y hole compensation used | | |

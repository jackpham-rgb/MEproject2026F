# Bambu Lab A1: setup, calibration and maintenance

I printed the first version of this robot on a used Creality CR-6 SE. Every hole came out about 1 mm small, and I spent more time tuning the printer than printing. This is the checklist I use to get a Bambu Lab A1 (new, used or thrifted) to a known-good state before printing the robot's parts.

Work through it in order. Each part depends on the one before: no amount of slicer tuning fixes a loose belt or a worn nozzle.

1. [Before you buy or power on a used printer](#1-before-you-buy-or-power-on-a-used-printer)
2. [Open it up and inspect (cold, unplugged)](#2-open-it-up-and-inspect-cold-unplugged)
3. [Clean and lubricate](#3-clean-and-lubricate)
4. [Automatic calibration (on the printer)](#4-automatic-calibration-on-the-printer)
5. [Filament calibration (Bambu Studio)](#5-filament-calibration-bambu-studio)
6. [Size and fit calibration](#6-size-and-fit-calibration)
7. [Print the robot parts](#7-print-the-robot-parts)
8. [Swapping parts](#8-swapping-parts)
9. [Troubleshooting](#9-troubleshooting)
10. [Maintenance schedule](#10-maintenance-schedule)
11. [Upgrades and spares worth buying](#11-upgrades-and-spares-worth-buying)
12. [Any used printer, any brand](#12-any-used-printer-any-brand)
13. [My printer record](#13-my-printer-record)

Official guides are on the [Bambu Lab wiki (A1)](https://wiki.bambulab.com/en/a1). Menu names change between firmware versions, so if a menu below doesn't match yours, search the wiki for the same name.

---

## 1. Before you buy or power on a used printer

| Check | Why | How |
|---|---|---|
| **Heatbed cable recall** | In 2024 Bambu recalled A1 printers because the heatbed cable could wear through (risk of shock or fire). | Read the serial number on the QR sticker at the back right. If the **6th character is "A"**, the printer was in the recall. Ask the seller for proof that the new heatbed cable was fitted, or contact Bambu support with the serial number. Don't use an affected printer until it has the new cable. [Recall FAQ](https://wiki.bambulab.com/en/a1/troubleshooting/a1-recall-faq), [CPSC notice](https://www.cpsc.gov/Recalls/2024/Bambu-Lab-Recalls-A1-3D-Printers-Due-to-Electric-Shock-and-Fire-Hazards) |
| **Account unbinding** | The printer is linked to a Bambu account. If the seller doesn't unbind it, you can't bind it to yours. | Ask the seller to unbind it in Bambu Handy or Bambu Studio before handing it over, or do it together. |
| **See it print** | Most faults only show while it moves. | Ask for a video of a print start (homing, bed levelling, purge line) and a finished print. If it's an A1 Combo, ask for a print that uses all 4 AMS lite slots. |
| **Hours and history** | Tells you how worn it is. | Print hours are in the printer's settings or in Bambu Handy. Ask what materials it printed: carbon or glass fibre filament wears a stainless nozzle and the extruder gears. |
| **What's in the box** | Spares cost money. | Spare hotend, build plate, PTFE tubes, the accessory box (grease, Allen keys, cleaning needle), the power cable. |
| **Price** | A worn hotend or plate is cheap; a bad frame or mainboard is not. | A worn nozzle, a scratched plate or a dirty extruder is a reason to pay less, not a reason to walk away. A bent frame, a burnt connector or a dead mainboard is. |

## 2. Open it up and inspect (cold, unplugged)

Unplug it, let the hotend cool, and go through every line. Tick it or note the fix.

**Frame and motion**

| [ ] | Part | Good | If not |
|---|---|---|---|
| [ ] | Frame screws (base to uprights, top bar) | Nothing creaks or shifts when you push the top of the frame | Tighten. A frame that won't sit square after tightening may be bent: check it against a square. |
| [ ] | X belt (along the gantry) | Even tension, all teeth present, no fraying, belt runs centred on the pulleys | Re-tension (section 8). Replace a belt with missing teeth. |
| [ ] | Y belt (under the bed) | Same as X | Same. [Y belt replacement guide](https://wiki.bambulab.com/en/a1/maintenance/a1-y-belt-replacement-guide) |
| [ ] | Z belt (links the two Z lead screws, under the top cover) | Tight, both sides of the gantry the same height | Measure the gantry height at both ends with a ruler from the base. Different = the Z belt skipped. [Z belt guide](https://wiki.bambulab.com/en/a1/maintenance/a1-z-belt-replacement-guide) |
| [ ] | Bed (Y) movement | Push the bed by hand (power off): smooth, no grinding, no play when you try to rock it | Clean and oil the Y rail (section 3). Play or grinding that stays after cleaning: Y bearings or rail, see [Y axis components](https://wiki.bambulab.com/en/a1/maintenance/guide-for-Replacing-y-axis-components). |
| [ ] | Toolhead (X) movement | Slide it along the gantry: smooth, no notches | Clean and oil the X rail. |
| [ ] | Z lead screws | Clean, thin layer of grease, no dried gunk | Clean and re-grease (section 3). |

**Toolhead**

| [ ] | Part | Good | If not |
|---|---|---|---|
| [ ] | Nozzle tip | Round, sharp-edged hole, no flattened or wedge-shaped tip, no burnt plastic packed around it | Swap the hotend (section 8). Takes a few minutes and needs no tools. |
| [ ] | Hotend heater assembly screws | Hotend doesn't move when you push it up and down by hand | Tighten the heater assembly screws. A loose hotend causes clicking, blobs and bad first layers. [Blob without heating](https://wiki.bambulab.com/en/a1/maintenance/hotend_blob_without_hotend_heating) |
| [ ] | Silicone sock | Present, not torn | Replace. Without it, plastic sticks to the heater block and the nozzle probe reads wrong. |
| [ ] | Extruder gears | Remove the front cover: the teeth are clean, not filled with plastic dust | Brush the dust out. Worn or chipped teeth: replace the gear assembly. |
| [ ] | Filament cutter | The lever springs back by itself; the blade cuts filament cleanly | A cutter stuck half-way blocks the filament path and makes the extruder click. Replace the blade. |
| [ ] | PTFE tube | Cut square, fully seated, no kinks, no scorch marks | Cut 2 mm off square and re-seat, or replace. |
| [ ] | Hotend and part-cooling fans | Spin freely by hand, no wobble, no dust mat | Clean. Replace a fan that rattles or slows. |

**Bed and electronics**

| [ ] | Part | Good | If not |
|---|---|---|---|
| [ ] | Heatbed cable (back of the bed) | Strain relief in place, no cracked jacket, no bent pins, bends smoothly as the bed moves | Stop. Get the cable replaced before powering on. |
| [ ] | Build plate | Flat on the magnet, no deep gouges, coating not worn through in the middle | A worn plate costs less than any other repair. Replace it. |
| [ ] | Magnetic bed surface | Clean, nothing under the plate | Wipe it. One crumb under the plate ruins the first layer. |
| [ ] | Other cables (toolhead cable, motors, screen) | No chafed jackets, connectors fully seated | Re-seat, replace damaged cables. |
| [ ] | Power socket and mains cable | No scorch marks, no burnt smell | Stop: get the power supply checked before using it. |
| [ ] | AMS lite (Combo only) | Each slot feeds and retracts; hub gears clean; tubes clear | Clean the hub. Run a 4-colour test print. |

**First power-on**

| [ ] | Check | Good |
|---|---|---|
| [ ] | Temperatures at idle | Nozzle and bed both read room temperature (a dead sensor reads something wild) |
| [ ] | Heat test | Preheat nozzle to 220 °C and bed to 65 °C. Both get there in a few minutes and hold steady, no errors |
| [ ] | Firmware | Update to the latest version (Bambu Handy, Bambu Studio, or the screen). Newer firmware adds calibrations: for example, automatic flow dynamics calibration on the A1 needs firmware 01.04.00.00 or later |
| [ ] | Homing | Homes without grinding, no "homing failed" errors. If it fails, see [homing / levelling failure](https://wiki.bambulab.com/en/a1/troubleshooting/homing-leveling-failure) |

## 3. Clean and lubricate

Bambu's intervals are in the [A1 basic maintenance guide](https://wiki.bambulab.com/en/a1/maintenance/basic-maintenance). On a used printer, do all of it once at the start.

1. **Build plate:** warm water and dish soap, rinse, dry with a paper towel. Don't touch the print surface with your fingers after that. Fingerprint oil is the most common reason PETG doesn't stick.
2. **Rails (X and Y):** wipe off the old grease and dust with a lint-free cloth. Apply a thin layer of lubricant: the grease in the accessory box, or WD-40 Multi-Use, as Bambu's guide says. Move the axis back and forth by hand to spread it. [Lubricate Y axis](https://wiki.bambulab.com/en/a1/maintenance/lubricate-y-axis)
3. **Z lead screws:** move the toolhead to the purge wiper, wipe the old grease off both screws, apply a thin layer of grease to the working area, and run Z up and down to spread it.
4. **Extruder:** front cover off, brush plastic dust out of the gears and the cutter area.
5. **Purge area and wiper:** pick out old purge blobs and scrap plastic around the bed.

## 4. Automatic calibration (on the printer)

Do this after cleaning and belt tensioning, with the plate on the bed and nothing on it.

1. **Screen > Calibration**: select everything (bed levelling, vibration compensation, motor noise cancellation) and run it. Run it again any time you change a belt, move the printer or replace a hotend.
   - **Bed levelling** probes the bed with the nozzle itself (a pressure sensor in the hotend), so there's no paper test or Z-offset to set by hand. The nozzle must be clean, or it probes on top of the blob.
   - **Vibration compensation** measures each axis's resonance and cancels it (less ghosting). If it says "the resonance frequency of the X axis is low", the belt is loose: re-tension it (section 8).
   - **Motor noise cancellation** quietens the motors.
2. **Before each print:** in Bambu Studio's print dialog, keep **Bed levelling** on, and turn on **Flow dynamics calibration** for any new filament (it runs in the purge area before the print).
3. **If automatic bed levelling keeps failing** (after the bed was removed or the printer was knocked in shipping): Bambu has a manual tramming G-code. Put it on a microSD card and run it from the printer. [Manual bed tramming](https://wiki.bambulab.com/en/a1/maintenance/manual-bed-tramming)

## 5. Filament calibration (Bambu Studio)

Do this once for each new spool brand and type. All of it is in **Bambu Studio > Calibration** tab. Write each result in section 13.

0. **Dry the filament first.** PETG absorbs water: wet PETG strings, pops and prints weak, and no calibration fixes it. 4 to 6 h at about 65 °C in a filament dryer or a dry box.
1. **Temperature tower:** Calibration > Temperature. Pick the block with the cleanest bridges and overhangs and the least stringing, then set that temperature in the filament preset. Check layer strength too: snap the tower. Bad layer bonding = go hotter.
2. **Flow dynamics (pressure advance):** Calibration > Flow Dynamics > Auto (needs firmware 01.04.00.00+). On a 0.2 mm nozzle, or if auto fails, use Manual. [Flow dynamics guide](https://wiki.bambulab.com/en/software/bambu-studio/calibration_pa)
3. **Flow rate:** clean the plate, then Calibration > Flow Rate. Do **coarse** first, then **fine**. Pick the smoothest top surface. A result more than about 5 % from 1.00 usually means a partial clog or wet filament: fix that first. [Flow rate guide](https://wiki.bambulab.com/en/software/bambu-studio/calibration_flow_rate)
4. **Max volumetric speed:** Calibration > Max Flowrate. Note where the print starts to fail and set the preset about 10 % below it. Only matters for fast prints.
5. **Retraction:** Calibration > Retraction, if you still see stringing after drying and the temperature tower.
6. **Save** the results as a new filament preset (for example `PETG brand, my A1`), so every robot part uses the same numbers.

## 6. Size and fit calibration

This is the part that matters for the robot. The bearings, rods and servo horns only fit if the printed holes are the right size.

1. **XYZ cube (20 mm):** measure X, Y and Z with calipers, 3 times each.
   - All within ±0.1 mm: good.
   - X or Y off: check the belt tension first. Then compensate in the slicer, not in the firmware.
   - Only the bottom layers wider: elephant foot. Raise **Quality > Elephant foot compensation** (0.1 to 0.2 mm).
2. **Tolerance gauge:** print [the robot's tolerance gauge](../personal/old_print/tolerance_test/README.md) and test the real parts (6 mm rod, LM6UU, #6-32 screw, servo horn, 6807 bearing).
   - Holes too tight on the gauge: raise **Quality > X-Y hole compensation** in Bambu Studio, by about half the difference (it works on the radius), and print the gauge again.
   - Holes too loose: lower it.
   - Outside sizes wrong (posts, outlines): use **X-Y contour compensation** the same way.
   - Measure every hole twice, 90° apart. An oval hole means a loose belt on one axis.
3. **Save the compensation** in your process preset. Then a part re-printed months later still fits.

## 7. Print the robot parts

The plates in [hardware/print_plates](print_plates) were made in PrusaSlicer for the CR-6 SE. On the A1:

1. In Bambu Studio, import the STLs from [hardware/stl](stl) (or open the 3MF and keep the geometry only).
2. Printer: Bambu Lab A1, 0.4 mm nozzle. Plate: Textured PEI. Filament: your calibrated PETG preset (section 5).
3. Settings I use for every robot part:

| Setting | Value |
|---|---|
| Layer height | 0.2 mm |
| Walls | 4 |
| Infill | 25 to 30 % gyroid |
| Top / bottom layers | 5 / 4 |
| Supports | Only where the part shows it (the carriage prints on its side) |
| Bed | 70 to 80 °C, textured PEI, no glue, plate washed with soap |
| Nozzle | From your temperature tower (my PETG: about 235 to 240 °C) |
| Brim | On for tall thin parts (spine) |
| X-Y hole compensation | From section 6 |

4. The A1's bed is 256 x 256 mm, so the CR-6 SE plates (230 x 235 mm) fit as they are.
5. Let PETG cool before you take it off. Flex the plate and the part pops off. Don't pry with a metal scraper on textured PEI.

## 8. Swapping parts

All of these are on the [A1 wiki](https://wiki.bambulab.com/en/a1). Power off and let it cool unless a step says otherwise.

| Job | When | Short version |
|---|---|---|
| **Hotend (nozzle)** | Worn, clogged, or changing size | Front cover off, open the hotend latch, pull the hotend out, unplug its cable, fit the new one and close the latch. It can be done cold. Then run bed levelling. [Replace hotend](https://wiki.bambulab.com/en/a1/maintenance/replace-hotend) |
| **X belt tension** | "X axis resonance low" warning, ringing, oval holes | Toolhead in the middle of its Z travel. Loosen the tension screw at the back of the toolhead **1 turn** (H2.0 key). Move the toolhead along X a few times by hand. Tighten. Run vibration compensation. [Belt tension](https://wiki.bambulab.com/en/a1/maintenance/belt_tension) |
| **Y belt tension** | Same, on Y | Move the bed back, remove the cap over the tensioner. Loosen the 2 screws **1 turn** (not out). Push the bed back and forth 3 to 5 times, so the spring sets the tension. Tighten. Run vibration compensation. |
| **Filament cutter blade** | Extruder clicks; filament not cut cleanly | Front cover off, replace the blade, check the lever springs back. |
| **Extruder gears** | Worn teeth, slipping filament | Replace the gear assembly. A hardened-steel set lasts much longer. |
| **PTFE tube** | Kinked, scorched, or filament drags | Replace, cut square, push in fully. |
| **Build plate** | Worn coating, poor sticking even when clean | Swap. Keep a spare. |
| **Heatbed / heatbed cable** | Recall, damaged cable, heating errors | Follow Bambu's guide exactly, or have Bambu do it. A badly fitted bed cable is what the recall was about. |

## 9. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| First layer doesn't stick, corners lift | Fingerprints or oil on the plate; bed too cold | Wash the plate with soap and water. Bed 70 to 80 °C for PETG. Brim on. |
| First layer too squashed, elephant foot | Blob on the nozzle during probing; loose hotend | Clean the nozzle, tighten the heater assembly screws, re-run levelling. Elephant foot compensation 0.1 to 0.2 mm. |
| First layer uneven across the bed | Bed out of tram, debris under the plate | Clean under the plate, run full bed levelling, then manual tramming if it still fails. |
| Extruder clicks | Partial clog, cutter stuck half-way, loose heater screws, too fast for the temperature | Check the cutter lever, tighten the heater screws, cold pull or swap the hotend, lower the speed or raise the temperature. |
| No filament comes out | Clog in the nozzle or extruder; filament cut and stuck | [Which part is clogged](https://wiki.bambulab.com/en/a1-mini/troubleshooting/how-to-check-which-part-is-clogged) (A1 mini page, same toolhead idea). Swap the hotend to test. |
| Stringing, rough surface, popping sounds | Wet filament | Dry it. Then re-check temperature and retraction. |
| Ghosting / ringing on walls | Loose belt, no vibration compensation | Re-tension, run vibration compensation. |
| Holes too small, parts don't fit | Slicer compensation not set; over-extrusion | Flow rate calibration, then X-Y hole compensation (section 6). |
| Layer shift | Belt slipping, something hit the nozzle, loose pulley | Check belts and pulleys; remove debris; lower speed for that part. |
| Gantry tilted (one side higher) | Z belt skipped a tooth | Re-sync the Z belt per the Z belt guide. |
| "Homing failed" / "levelling failed" | Dirty nozzle, debris on the plate, bed out of tram | Clean nozzle and plate, check the plate sits flat; [homing / levelling failure](https://wiki.bambulab.com/en/a1/troubleshooting/homing-leveling-failure). |
| Blob of plastic around the heater block | Leak at the nozzle joint, loose heater | Swap the hotend; tighten the heater assembly screws. |
| Prints lean backward or sideways | Loose belt or loose pulley set screw | Check tension and pulleys, then calibrate again. |
| AMS lite fails to load | Worn hub gears, blocked tube, tangled spool | Clean the hub, check the tube, re-wind the spool. |

**Cold pull** (clears a partial clog without removing the hotend): heat to about 240 °C for PETG (220 °C for PLA), push filament in by hand until it comes out of the nozzle, let it cool to about 90 to 100 °C, then pull it out firmly. The tip should come out with the shape of the nozzle and any dirt on it. Repeat until it comes out clean.

## 10. Maintenance schedule

The A1 also reminds you on screen (around every 150 print hours).

| Interval | Job |
|---|---|
| Every print | Plate clean and dry; nozzle clean before levelling; filament dry |
| Weekly / 50 h | Wash the plate with soap; clear the purge area; check the nozzle tip |
| Monthly | Clean and oil the X and Y rails; brush out the extruder; check belt tension |
| Every 3 months | Clean and grease the Z lead screws; check the heatbed cable and all connectors; check fans |
| As needed | Hotend, cutter blade, PTFE tube, build plate, extruder gears |

## 11. Upgrades and spares worth buying

Ranked by what I'd buy first. Stay with Bambu or Bambu-compatible parts: the A1's auto-calibration depends on the hotend and sensor being what it expects.

| Item | Why |
|---|---|
| Filament dryer or a sealed box with desiccant | PETG and the robot's fits depend on dry filament. Biggest single quality improvement. |
| Spare hotend, 0.4 mm | A clog becomes a quick swap instead of a repair. |
| Spare textured PEI plate | Plates wear; PETG sticks best on a clean, fresh one. |
| 0.6 mm hotend | Faster, stronger walls for robot parts that don't need fine detail (base, tray, spine). |
| Hardened-steel hotend | Only if you print carbon or glass-filled filament. Otherwise stainless is fine. |
| Hardened-steel extruder gear assembly | Lasts longer, cheap. |
| Spare cutter blade, PTFE tubes | Cheap; they're the usual small failures. |
| Digital calipers | You can't calibrate fits without measuring. |

Skip: glue sticks on textured PEI with PETG (not needed when the plate is clean), random third-party hotends, and firmware mods.

## 12. Any used printer, any brand

The same order works for any used or thrifted printer (that's how I fixed the CR-6 SE):

1. **Safety first:** mains wiring, the bed cable, burnt connectors, any recall on the model.
2. **Mechanical:** frame square, belts tight and whole, wheels or rails smooth with no play, Z screws clean, both sides of the gantry the same height.
3. **Hotend:** new nozzle (a used one is usually worn), PTFE seated, fans working, thermistor reads room temperature cold.
4. **Extruder:** gears clean, arm not cracked (plastic extruder arms crack on many older printers, e.g. the CR-6 SE), steps calibrated (mark 120 mm, extrude 100 mm, measure).
5. **Firmware:** update; on older printers run PID tuning for the hotend and bed.
6. **Bed:** level / tram, check flatness with a straight edge.
7. **Filament calibration:** temperature, flow, retraction.
8. **Size calibration:** cube, then a fit test with your real parts.

The difference with the A1: steps 5 and 6 (and the extruder steps) are done for you by the auto-calibration.

## 13. My printer record

Fill this in and keep it with the printer. Re-check after any repair.

| Item | Value |
|---|---|
| Serial number (6th character) | |
| Recall status / new heatbed cable fitted | |
| Bought from / date / price | |
| Print hours at purchase | |
| Firmware version | |
| Hotend fitted (size, stainless / hardened) | |
| Belt tension done (date) | |
| Auto-calibration done (date) | |
| Lubrication done (date) | |

| Filament | Temperature | Flow dynamics (K) | Flow rate | Max flow | Retraction |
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

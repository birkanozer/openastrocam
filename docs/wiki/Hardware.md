# Hardware

What OAC runs on, how the parts connect and the rules that keep them alive. The pin-by-pin source for the Robin E3 is
[docs/wiring.md](https://github.com/birkanozer/openastrocam/blob/dev/docs/wiring.md) in the repository; this page has
what you need to build one.

## Parts list

| Part | Qty | What OAC uses | Notes |
| --- | --- | --- | --- |
| Mount | 1 | OpenAstroExplorer (OAE) | Mechanical design by OpenAstroTech (CC BY-NC 4.0), not part of this project. |
| Controller | 1 | MKS Robin E3 v1.1 (STM32F103RC, 4 onboard TMC2209) | Other boards: [Supported Boards](Supported-Boards). |
| Flasher | 1 | ST-Link V2 (or clone) | For the controller, over SWD. Only needed to install or update OAC Motus (the mount controller). |
| RA and DEC motors | 2 | The OAE's NEMA 17 steppers | On the X (RA) and Y (DEC) driver sockets. |
| AZ and ALT motors | 2 | 28BYJ-48, modded to bipolar | On the Z (AZ) and E (ALT) sockets. Optional. |
| Focus motor | 1 + 1 | Stock 5 V 28BYJ-48 on a ULN2003 board | Inside the camera module, driven by the ESP32. Optional. |
| OAC Iris (the camera module) | 1 | ESP32-S3 WROOM CAM (Freenove layout, 16 MB flash, 8 MB PSRAM) with an OV5640 | Serves the phone page and does all camera work. |
| microSD card | 1 | Any, FAT32 | In the ESP32 board: photos, sessions, star catalog. |
| Onboard screen | 1 | Stock Ender-3 LCD (ENH12864Z-1, 128x64, knob, buzzer) | Optional. Runs the mount without a phone. |
| Power | 1 | 12 to 24 V supply, for example a USB-PD trigger (ZY12PDN) giving 15 V from a power bank | |
| Fuse | 1 | 3 A fuse with holder | Between the supply and the board; the 15 V tap for the link cable comes after it. |
| Camera module power | 1 | Mini-360 buck converter, set to 5.1 V | Inside the camera module, fed with 15 V over the link cable. |
| Buck output capacitors | 1 + 1 | 100 µF electrolytic (16 V or more, 8 x 12 mm) and 10 µF ceramic | Across the Mini-360's output pads. The electrolytic is polarised: + to OUT+ (5.1 V), the striped (−) lead to OUT−. |
| Hold-up diode D1 | 1 | Schottky SS54 or SB540 (5 A, 40 V; through-hole: SB560 or MBR745, not a 1N5822) | **Optional, not bench-tested.** In the 15 V line after the PD trigger, anode at the trigger. See [Power hold-up](#power-hold-up-optional). |
| Hold-up capacitor C1 | 1 (or 2 or 4) | 2200-4700 µF low-ESR electrolytic, 105 °C, 25 V (35 V if the bank offers 20 V, 50 V on 24 V) | **Optional.** After D1, before the fuse. Or 2 x 2200 µF, 4 x 1000 µF. |
| Mini-360 input capacitors C2 | 1 + 1 | 47 µF 35 V electrolytic and 100 nF 50 V ceramic | **Optional.** Across the Mini-360's input, in the camera module. Skip if it already has 22 µF or more there. |
| Surge limiter | 1 | SMBJ16A TVS | **Optional**, fixed 15 V rail only. Across C1. |
| Inrush limiter | 1 | NTC, about 5 Ω, 3 A or more | **Optional**, only if the bank trips on C1. In the source line ahead of D1. |
| Link cable | 1 + 2 | A data-capable USB-C cable (a charge-only one carries no serial) between two USB-C breakout boards | Carries serial and 15 V: **not USB**. See below. |
| Data line resistors | 2 | 220 Ω | One on each data line, at the controller end. |
| Supply sense plug | 1 + 1 | 100 kΩ and 10 kΩ resistors, 1 % | Optional. Lets the board read its supply voltage ([Supply Sense](Supply-Sense)). |
| Camera temperature sensor | 1 | MF52-10K 1 % epoxy bead NTC, 3 mm (B 3950 assumed: confirm it on the listing) | Optional, not bench-tested. On the camera module's back right behind the sensor, through a hole in the heatsink base. |
| Sensor divider resistor | 1 | 10 kΩ 1 % metal film, 1/4 W | 3V3 to GPIO2. A 5 % part works with its measured value entered on the phone. |
| Sensor capacitor | 1 | 100 nF X7R 50 V ceramic | GPIO2 to GND, at the pin. |
| Thermal paste | a dab | Non-conductive | Under the NTC bead. Thermal epoxy only after the reading is validated. |
| Heat-shrink and Kapton tape | a few cm, a strip | Any | Heat-shrink on both NTC leads; Kapton over the hole holds and insulates the bead. |
| Printed parts | 1 set | Camera box with kinematic eyepiece rings, focus motor mount | `hardware/02_enclosures/iris-box/`, `hardware/02_enclosures/focus-mount/` in the repository. |
| Phone | 1 | Any phone with Safari, Chrome or Firefox | No app to install. |

"1 + 1" means one of each of the two parts named; "1 + 2" one cable and two breakouts.

## How it fits together

[![System overview: supply, fuse, Robin E3, motors, LCD, link cable, camera module](images/wiring-overview.png)](images/wiring-overview.svg)

*The whole rig. Each part has its own picture below; click a picture for the sharp (SVG) version.*

Motus owns all motion, limits and settings. Iris (ESP32) serves the phone page over WiFi, shares Motus
between the phone, Stellarium and its own checks, and does everything with the camera. The phone does the sky maths
and the user interface.

## Robin E3 connections

[![Robin E3 connections: supply and fuse, link cable breakout with 220 Ω resistors, supply sense plug, LCD, four motors](images/wiring-robin-e3.png)](images/wiring-robin-e3.svg)

*Pins are drawn by name, not in their order on the board. Not yet checked on our board (marked ⚠ in
[docs/wiring.md](https://github.com/birkanozer/openastrocam/blob/dev/docs/wiring.md)): the motor plug order, the Z socket's
STEP/DIR/EN pins and the J24 pin order; wiring.md does not say which pin of the NeoPixel header carries PA2.
Take the cable's GND from the Power in − terminal. The NeoPixel header and J24 carry 5 V next to PA2 / PA3:
meter the pin first and wire only the signal pin, never the 5 V one.*

### Motors (TMC2209 sockets)

| Socket | Axis | STEP | DIR | EN | UART |
| --- | --- | --- | --- | --- | --- |
| X | RA | PC0 | PB2 | PC13 | PC7 |
| Y | DEC | PC2 | PB9 | PB12 | PD2 |
| Z | AZ | PC14 | PC15 | PB8 | PC12 |
| E | ALT | PB4 | PB3 | PB5 | PC11 |

Motor connectors are XH2.54-4P.

### AZ and ALT: the bipolar 28BYJ-48 mod

1. Open the blue cap and cut the PCB trace that joins the red common wire to the coil centres. Drop the red wire.
2. **Find the two coils by continuity, not by colour.** Of the six pairs of the four wires, two read about 44 to
   100 Ω (one coil each); the other four read open.
3. Wire one coil to the socket's A pins and the other to the B pins. If the motor only shakes, recheck the pairs; if it
   turns the wrong way, swap the two wires of one coil (or use Settings > Motors > Invert).
4. Write down the coil resistance: it is `AZ_COIL_RESISTANCE_OHM` / `ALT_COIL_RESISTANCE_OHM` in the config.

The firmware keeps these drivers off until their current is set over UART, and refuses every move on an axis whose
driver does not answer, so a 5 V motor on a 12 to 24 V board is safe. The example config asks for 230 mA peak (about
153 mA RMS) with a 30 % hold, released when idle.

### Focus motor

[![Focus motor: ESP32 GPIO1, 14, 21, 47 to ULN2003 IN1 to IN4, power from the Mini-360](images/wiring-focus.png)](images/wiring-focus.svg)

The focus 28BYJ-48 plugs into the ULN2003 board inside the camera module; the ESP32 drives it on GPIO1, 14, 21 and 47
(IN1 to IN4). If it turns the wrong way, set `OAC_FOCUS_INVERT 1` in the Iris config. A fallback on Motus
itself (ULN group B: PA7, PC4, PC5, PC10) still exists but is off in the example config.

### Home: no sensor

There are no switches and no level sensor: you set home at the OAE marks by eye (RA counterweight down, DEC along the
polar axis; the phone's Adjust > Set home for all or the LCD's Adjust > Set home) and plate solving refines it
([Onboarding](Onboarding)). An MPU-6050 left from v0.18 is ignored: unplug it.

### Onboard screen

The stock Ender-3 LCD plugs with its own cable into the header labelled **"Ender-3 EXP1"** (the third 10-pin header).
Power off, key matched. If the screen shows garbage, raise `LCD_SPI_HALF_PERIOD_NS` (for example to 1000). If the
knob turns the wrong way, flip `ENCODER_INVERT`.

### Flashing header

ST-Link on the SWD header J1: SWDIO (PA13), SWCLK (PA14) and GND only. Leave the ST-Link's 3V3 pin unconnected (it would
power the board's 3.3 V rail and hide a missing supply). Firmware goes to `0x08000000`.

## The Motus to ESP32 link cable: not USB

Motus and the camera module are joined by an ordinary USB-C cable between two USB-C breakout boards. It carries
Motus's serial port and **15 V on VBUS** (the camera module makes its own 5.1 V from it). **It is not USB.**

[![Link cable: Robin E3 pins, two USB-C breakouts and their contacts, camera module pins](images/wiring-link-cable.png)](images/wiring-link-cable.svg)

*The breakouts join both contact rows, so the plug works either way round; CC1/CC2 carry nothing. Use a data-capable
cable (a charge-only one has no D+/D-). Meter the NeoPixel header and J24 first: each has a 5 V pin next to PA2 / PA3.*

| Cable line | USB-C contacts | controller end | Camera module end |
| --- | --- | --- | --- |
| VBUS | A4, A9, B4, B9 | 15 V from the fused PD-trigger output | Mini-360 IN+ (never the ESP32's 5 V pin) |
| GND | A1, A12, B1, B12 | Motus's Power in − terminal | Mini-360 IN-, the module's ground |
| D+ | A6, B6 | PA2 (USART2 TX) through 220 Ω | GPIO41 (RX) |
| D- | A7, B7 | PA3 (USART2 RX) through 220 Ω | GPIO42 (TX) |

- **Never plug it into a computer, phone, charger or power bank.** 15 V on a USB port's VBUS can destroy that
  device, and it puts USB signals on the board's serial pins.
- **Never plug it into the ESP32 board's own USB-C port**, and unplug the link cable before connecting that port to a
  computer to flash it: 15 V there would destroy the board and the computer behind it.
- **Label both ends "15 V – NOT USB".**
- Safer still: use a **non-USB connector** for this link (a GX12 4-pin aviation connector or a JST-SM), which nothing
  else fits. The label is then a second line of defence.
- The 220 Ω resistors on the data lines limit damage on those lines from a wrong plug; they do not make 15 V on VBUS
  safe.
- **Power Motus off** before connecting or disconnecting the cable.

## Camera module power

[![Camera module power: cable VBUS to the Mini-360, its 5.1 V output with two capacitors to the ESP32 and the ULN2003](images/wiring-camera-power.png)](images/wiring-camera-power.svg)

*The picture shows a hand-wired module.*

- A Mini-360 buck converter inside the module makes 5.1 V for the ESP32 (about 0.5 A) and the focus motor (about
  0.24 A) from the cable's 15 V: about 0.3 A in the cable.
- **Set 5.1 V before connecting anything.** The factory output can be anywhere up to the input voltage and would
  destroy the ESP32. Power the bare converter from 15 V with only a meter on its output, turn the trim pot to 5.10 V
  (5.0 to 5.2 V is fine), then seal the pot (nail varnish or hot glue).
- **Feed it 15 V only.** Its input limit is about 23 V: never tap a 20 or 24 V supply.
- Solder a 100 µF electrolytic (16 V or more; 47-470 µF at 10 V or more, or a 100-220 µF polymer, also work) and a
  10 µF X7R ceramic (16 V or more, 0805 or 1206) across its output. Without a 10 µF ceramic, use 2 x 1 µF X7R in
  parallel, 4 x 1 µF, or one 1-2.2 µF polyester film at 63 V. For the 100 µF, avoid plain tantalum and 6.3 V parts. Avoid Y5V / Z5U and 6.3 V / 10 V ceramics: they keep only
  a fraction of their value at 5 V.
- One ground path: the module's ground reaches Motus only through the cable. Do not tie it to the telescope or the
  mount.
- Use 22 AWG for the 15 V tap and keep it short, after the 3 A fuse.

## Camera module PCB (v0.1, not built yet)

One 58 x 58 mm board in place of the ESP32 board, the Mini-360, the ULN2003 board and the wiring between them. Parts, soldering order and
meter checks: [build guide](https://github.com/birkanozer/openastrocam/blob/dev/hardware/01_electronics/iris-board/README.md).

- Its MOTUS socket carries 12-20 V, **not USB**.
- Never plug the link cable and a PC's USB in together: its two diodes are meant to allow it, but that is not measured yet.
- Its **JP1** jumper only switches the RX/TX lights.

## Power hold-up (optional)

*Optional, not bench-tested: the values are estimates and the rig runs without it.*

A power bank can drop its output for a moment when a second device is plugged into it, and Motus then resets
(home, clock and tracking are runtime only) and so does Iris. A diode and a capacitor on the 15 V rail ride through
a short dropout.

[![Power hold-up: PD trigger, D1, C1, 3 A fuse and loads; C2 at the Mini-360 input in the camera module](images/wiring-power-holdup.png)](images/wiring-power-holdup.svg)

On the 15 V rail the order is: PD trigger output, **D1**, **C1**, the existing 3 A fuse, then the loads (the Robin E3
and the link-cable tap). The fuse stays after C1 so a short downstream still blows it.

- **D1**: Schottky SS54 or SB540 (5 A, 40 V; through-hole: a 5 A part such as SB560 or MBR745; a 1N5822 is only 3 A, too small), anode at the PD trigger. Without it C1
  empties back into the trigger and the dead bank. It drops about 0.4 V (the Robin E3 takes 12-24 V).
- **C1**: 2200-4700 µF low-ESR electrolytic, 105 °C. Voltage: 25 V on a fixed 15 V rail, 35 V when the bank can offer
  20 V, 50 V when the Robin E3 runs from 24 V. 2 x 2200 µF or 4 x 1000 µF give the same total and are easier to fit.
  Avoid ceramic, tantalum and a bare supercap; a hybrid polymer of 330-470 µF covers only about 10-20 ms.
- **Hold time** from 15 V down to about 7 V (where the Mini-360 drops out; the Robin E3's own regulator may reset earlier, so these are upper bounds for Motus): t ≈ 88 x C[F] / P[W]. At about 4.5 W (Iris and camera): 2200 µF about
  40 ms, 4700 µF about 90 ms, 2 x 4700 µF about 180 ms; roughly half with Motus tracking (estimate).
- A **USB-PD renegotiation** (0.3-1 s, VBUS to 0 V) is not covered by capacitors: that needs a small battery or
  supercap UPS, or a separate bank.
- **Inrush**: a large C1 can trip the bank's over-current protection when power comes back. Fit one capacitor first; if
  the bank hiccups, add an NTC inrush limiter (about 5 Ω, 3 A or more) in the source line ahead of D1.
- **Supply sense** (tapped after the fuse) reads about 0.4 V low with D1 fitted and follows C1 during a dropout; the 20 V
  calibration absorbs the steady drop: see [Supply Sense](Supply-Sense).
- **TVS** (optional): an SMBJ16A across C1, only on a fixed 15 V rail (it conducts at 20 V). It limits spikes; it does
  not protect the Mini-360 (23 V input limit) from a 20 V source.
- **C2** (optional), at the Mini-360's input in the camera module: 47 µF 35 V electrolytic and 100 nF 50 V ceramic. Its
  ESR damps the hot-plug ringing on the cable's VBUS; a ceramic alone can ring to about twice the supply. Alternatives:
  22-100 µF at 25-35 V, electrolytic or polymer. Skip it if the board already has 22 µF or more at its input.
- Capacitors do not make a wrong source safe: a charger that negotiates 20 V still gives the Mini-360 more than its
  23 V limit.

## Motus power board (v0.1, prototype)

> **Prototype: not built or tested yet.** Do not order it for your own mount before this note is gone.

A custom PCB that takes the place of the OAE board 1.0 in the mount and carries the PD input, the hold-up capacitors,
the supply-sense divider and the link socket. Files and details:
[hardware/01_electronics/motus-power-board](https://github.com/birkanozer/openastrocam/tree/dev/hardware/01_electronics/motus-power-board).

![Motus power board: both USB-C sockets on the left edge, four lying capacitors in front, the Robin's connectors on the right edge](images/motus-power-board-iso.png)

![Motus power board from above: PD IN, IRIS LINK, voltage jumper, test pads, Robin signal and power connectors](images/motus-power-board-top.png)

**PD IN and IRIS LINK look the same.** The charger goes into PD IN, beside the voltage jumper; IRIS LINK is beside the
capacitors and is not USB.

### Voltage jumper J5

The board asks the charger for 12, 15 or 20 V. One jumper shunt on the J5 row marked **12V**, **15V** or **20V**
picks the voltage. The 20V row connects nothing: it is a parking spot for the shunt.

- **No shunt means 20 V.** A lost shunt does not leave the board off; it asks for 20 V.
- **One shunt only.** Two shunts give a setting the PD chip does not know.
- **Unplug the charger before you move the shunt.** The chip reads the setting when power comes on.
- **The link cable carries the same voltage.** The hand-wired camera module's Mini-360 is meant for 15 V (see
  [Camera module power](#camera-module-power)); its limit is about 23 V, so 20 V leaves little margin. A camera
  module board with a wider input is planned.
- **Set Motus's supply to match** (Settings > Supply, or Supply Auto with the
  [supply sense](Supply-Sense)), so the motor speeds suit the voltage.
- **A charger without the level you ask for:** the PD chip's datasheet does not say whether it then drops to the
  next lower level (20 to 15 V) or stays at 5 V. At 5 V the board stays off (the green LED is dark): move the shunt
  to a lower row.
- The board switches its output on at any level from 12 V up and keeps it off at 5 V.

These warnings are printed on the board next to J5.

### Motus box: for the board and the Robin E3 (v0.1, prototype)

Printed parts for the mount: one lid over the power board and over a tray beside it, on the AZ motor side, that holds the
Robin E3. Not printed or tried on a mount yet. Print files and the source model:
[hardware/02_enclosures/motus-box](https://github.com/birkanozer/openastrocam/tree/dev/hardware/02_enclosures/motus-box). The pictures are drawings
from the model; the boards in them are plain blocks.

![The box on the mount: orange lid, yellow tray, white cover over the screen socket](images/motus-box-on-mount.png)

The parts, from the top: cover, lid, power board (green), Robin E3 (blue), tray.

![The box taken apart](images/motus-box-exploded.png)

Without the lid. The red cable is the Robin's supply, in the channel behind it.

![Inside the box: power board in the mount, Robin E3 in the tray, supply cable behind the Robin](images/motus-box-inside.png)

The other side of the mount: PD IN and IRIS LINK.

![The two USB-C openings in the lid](images/motus-box-usb-side.png)

#### Assembly and screws

| Where | Screw | Into |
|---|---|---|
| Robin E3 to the tray | 5 x M3 x 6 | the plastic posts |
| Lid to the mount, front | 2 x M3 x 20, through the power board | the mount's M3 holes |
| Lid to the mount, rear | 2 x M3 x 12 | the mount's M3 holes |
| Lid to the tray | 4 x M3 x 8 | 4 M3 heat-set inserts in the tray |

Screw heads at most 6 mm wide. Do not use longer screws: they reach the bottom of the mount's holes before they clamp the lid.
The mount's four holes are made for M3 heat-set inserts; if yours are empty, put inserts of at most 5 mm in first.
Everything is done with the power unplugged.

1. Melt the four inserts into the tray's corners. Lay the Robin E3 in from the rear, push it forward so that its USB socket and card slot
   meet their openings, and fix it with five M3 x 6. Solder tails under the board must be shorter than 2.5 mm: trim longer ones.

   ![Step 1: four heat-set inserts in the tray (one is behind the board), five M3 x 6 through the Robin E3](images/motus-box-step-1.png)

2. Lay the power board in the mount and set its voltage shunt. Connect the motors and the supply cable to the Robin, and the supply cable
   and the link cable to the power board. The cables pass over the tray's half-height wall,
   under the lid. The supply cable runs outside the tray: from J2, the Robin's screw terminal that faces the rear, out through the slot in
   that wall, under the AZ motor and up between the mount and the tray. Do not use the PWR pair of J3 beside it: it opens against the tray's long wall. Keep the thin
   TX/RX/GND wires twisted together and away from the motor cables.
3. Put the lid on at a slant: Robin side about 4 mm higher and the lid 0.4 mm to the left, so that its two USB-C holes slip over the
   sockets, then lower it. Screw it to the mount: M3 x 20 in front, M3 x 12 at the rear.
4. Hold the tray against the lid from below and fix it with four M3 x 8 from above. Plug in the screen, then clip the cover in.

   ![Steps 3 and 4: two M3 x 20 and two M3 x 12 into the mount, four M3 x 8 into the tray, the cover on top](images/motus-box-step-2.png)

#### Screen case

The screen stays loose on its own cable, in a hand-held case: hang it by the hole, or put it on the magnet dock strapped to a
tripod leg. The case fits the stock Ender 3 LCD (ENH12864Z-1), not the V2's colour screen.

![Screen case from the front and the back, and the magnet dock](images/motus-screen-case.png)

## Safety

- **Flash Motus only with the board on its 12/24 V supply**, and never wire the ST-Link's 3V3 pin. An ST-Link alone
  back-powers it at about 2 V.
  Flashing overwrites the board's factory image (about 31 KB at `0x08000000`, probably the MKS bootloader, so SD-card
  updates stop working); read the factory flash out first if you want to go back to it.
- **Unplug the link cable before connecting the ESP32's own USB-C port** to a computer. A hand-wired module
  also needs its Mini-360 disconnected. Never let link power and PC USB feed the ESP32 at the same time. The
  one case with both cables in is the [USB console](Advanced-Usage) on a hand-wired module, its Mini-360 disconnected.
- **Power Motus off before connecting or disconnecting** the link cable or the supply-sense plug.
- **Change the default WiFi password** (`OAC-Iris` / `oac12345`): anyone on the WiFi can drive the mount.
- **Keep a hand on STOP** during GoTos and any first test. Any STOP (phone, Stellarium, a click on the LCD) halts
  every motor.
- Try homing, limits and the first GoTos with the mount **unloaded**.

## Optional extras

- **Supply sense plug** on J8: lets Supply Auto follow a 15 V power bank or a 20 V adapter by itself.
  [Supply Sense](Supply-Sense).

  [![Supply sense plug: R_top at the fuse tap, R_bot in the J8 plug](images/wiring-supply-sense.png)](images/wiring-supply-sense.svg)
- **USB on the Robin E3** (mini-B, CH340, 19200 baud): LX200 for ASCOM, Stellarium desktop or debugging.
- **USB console on Iris** with the link cable connected (a home PC that triggers updates): hand-wired modules only,
  with the Mini-360 disconnected first. Read the warnings in
  [Advanced Usage](Advanced-Usage).

## Camera temperature sensor (optional, not bench-tested)

Optional: dark signal grows about 9 % per °C, so Iris can pick the master dark by the camera's temperature
instead of one fixed one ([Dark frames](Camera-and-Imaging#dark-frames)). On by default (Settings > Camera
switches it Off). With no NTC fitted it shows no reading and darks stay `notemp`: Iris probes GPIO2 with the
chip's internal pull-down first (a floating pin, or one with only an LED, reads near 0 V: "no sensor"), and a reading
counts only after 30 s of steady values (15 in a row within 2 °C). Not bench-tested.

[![Camera temperature sensor: 3V3, 10 kΩ, GPIO2, NTC to GND, 100 nF at the pin, the drilled heatsink, the readings](images/wiring-temp-sensor.png)](images/wiring-temp-sensor.svg)

- **Mounting.** The 3 mm bead cannot sit under the heatsink: drill a 3.5 mm hole through the heatsink base (never into
  a fin; deburr it), cut the adhesive pad to match, set the bead on the module's back through the hole in
  non-conductive thermal paste, put heat-shrink on both leads (bare leads touch the aluminium) and hold it with Kapton
  tape over the hole. Reversible first (paste and Kapton), thermal epoxy only after the reading is validated. It reads
  the module's back near the sensor, an offset from the die; darks and lights use the same sensor, so a constant offset
  cancels.
- **Range** about -23 °C to +60 °C. A node at 3050 mV or more (an open NTC, or colder than about -23 °C) shows "no
  reading", never "cold"; the cut-off is to be confirmed on the bench.
- **Pin.** GPIO2 is the ESP32-S3 CAM's only free ADC1 pin (the camera, the focus motor and a strapping pin take the
  others; ADC2 does not work with WiFi on).
- **IO2 LED.** Some Freenove-style boards have a blue LED on IO2. It pulls the reading on cold nights and, with no NTC
  fitted, would make a plausible but wrong temperature: the pull-down probe and the 30 s steadiness check keep that out
  of the darks, but lift the LED's resistor if yours has one and you fit an NTC ([docs/wiring.md](https://github.com/birkanozer/openastrocam/blob/dev/docs/wiring.md)).
- **Divider resistor.** A 5 % part shifts every reading by about ±1 °C (1 %: ±0.2 °C): enter its measured value in
  Settings > Camera.

# CAN Sensor Hub: V0.1 to V0.2

Status: ERC/DRC checked, not yet fabricated or tested.

![Board dropping into the case and the lid closing](images/case_assembly.gif)

More renders are in `images/`. The WAGO, USB-C, inductor and buttons in them are simplified models.

## Fixes

| V0.1 problem | V0.2 |
|---|---|
| Q3 (AO3401A) used a simulation symbol numbered D1/G2/S3. The real SOT-23 is G1/S2/D3, so 5 V from the buck never reached the board correctly. | Correct symbol and pinout |
| Q1/Q2 (DIO level shifters) had the same pinout error, and the fitted part (SI2301CDS) is P-channel. The circuit needs N-channel. | BSS138, correct pinout |
| USB wired to OTG_HS (PB14/PB15), which the ROM DFU bootloader did not see | OTG_FS (PA11/PA12) |
| 8 MHz crystal load caps 4.3 pF | C1/C2 10 pF |
| QSPI chip select on PB6 needed a GPIO workaround | PC11 (QUADSPI bank 2 NCS) |
| D6 (buck catch diode) and D5 (USB OR-ing) rated 200 mA | D6 SS34 (3 A), D5 B5819W (1 A) |
| VBUS_5V floated with USB unplugged, so Q3's gate was undefined | R19 10k pull-down |
| VREF+ unconnected | Tied to 3V3 |
| Buck input cap 4.7 uF | C16 10 uF 25 V |
| No reverse-polarity protection (REQ-8) | D7 SS34 in series with +12V |
| No optional I2C pull-ups (REQ-6) | R20-R25 4.7k footprints, not fitted |
| 12-way WAGO | 4-way 2601-1104: +12V, GND, CANH, CANL |

## MCU

U7 is now STM32F765VGT6 (LCSC C435845) instead of STM32F722VET6 (C132372). The LQFP-100 pinout is identical, so the layout did not change and either part fits.

- Rebuild firmware for the F765: 1 MB flash and 512 KB RAM (F722: 512 KB and 256 KB).
- The flash sector layout differs. Check any code that erases or writes internal flash.

## Firmware pin changes

| Signal | V0.1 | V0.2 |
|---|---|---|
| USB D-/D+ | PB14/PB15 (OTG_HS) | PA11/PA12 (OTG_FS) |
| CAN1 RX/TX | PA11/PA12 | PD0/PD1 |
| DIO_0/DIO_1 | PD0/PD1 | PB14/PB15 |
| QSPI NCS | PB6 | PC11 |

PA9 is USART1_TX, so disable USB VBUS sensing.

If firmware uses the 32.768 kHz crystal (LSE), set its drive to medium-high or high. By AN2867's formula, X2 (70 k ESR, 6 pF) is beyond the lowest drive setting.

## Board

- 44.5 x 43 mm (V0.1: 56.75 x 52.6 mm overall), 4 layers. Every part is on the front; test pads and pin labels are on the back.
- JLCPCB places all SMT parts. Solder by hand: J12 (WAGO), J9/J10 (DIO), J11 (UART), J5 (SWD).
- Connector edges: I2C1 and I2C2 on the bottom, I2C3 and both DIO headers on the right, WAGO and USB-C on the top.
- The two 2.7 mm holes only locate the board on the case pegs. They are not screw holes.

## Crystals

Each crystal's two load capacitors sit next to it with matched traces: 2.4 mm each for X1, 1.9 and 2.0 mm for X2. All crystal routing is on the front with no vias, over the In1 ground plane.

## JLCPCB design rules

`CAN-Sensor-Hub-v1.kicad_dru` and the board setup hold JLCPCB's 4-layer, 1 oz limits, so KiCad's DRC checks them. The stackup is set to JLCPCB's default, JLC04161H-7628.

| Item | JLCPCB minimum | Board |
|---|---|---|
| Track width / spacing | 0.09 mm | 0.15 mm |
| Via hole / diameter | 0.2 / 0.45 mm | 0.3 / 0.5 mm |
| Component hole ring | 0.15 mm (0.2 preferred) | 0.2 mm |
| Unplated hole to copper | 0.2 mm | over 0.2 mm |
| Copper to board edge | 0.2 mm | 0.5 mm |
| Silkscreen stroke / text height | 0.15 / 0.8 mm (1.0 preferred) | 0.15 / 0.8-1.0 mm |

To meet these, the J4 ground pads were shortened by 0.05 mm at the peg holes, the J5 and J12 pads were widened slightly, two vias moved by 0.05 mm or less, and silkscreen outlines were trimmed away from pads.

## Buttons

- SW1 resets the MCU.
- SW2 replaces the BOOT0 jumper. The board boots normally with nothing fitted. For USB DFU, hold BOOT and tap RESET.

## SWD header

J5 is now a through-hole 2x5 1.27 mm header with the Cortex 10-pin layout. The J-Link EDU Mini cable has pin 7 blocked as a key, so pull pin 7 out of the header before soldering. Pin 1 is the square pad.

## Case

`case/` holds a base and a lid as STL (already in print orientation, no supports intended) and STEP. `sensor_hub_case.py` (CadQuery) regenerates both.

- Two pegs locate the board, and the halves clamp it. Nothing snaps: the robot screws hold it together.
- Three 5.4 mm holes for #10 screws. The two halves stack to 17.2 mm.
- Reachable when closed: all connectors except SWD and UART, the three LEDs, RESET (pen tip) and BOOT (paperclip).
- Not yet printed. The WAGO opening has 0.3 mm clearance on both sides and the rear (`WAGO_FIT`). Near the top it widens by 2 mm at the rear, because the lever overhang was not confirmed from a drawing. Set `WAGO_LEVER` to 0 if the levers do not need it.

## Wiring

- Power and CAN no longer pass through the board. Splice off-board and keep the CAN stub short.
- There is no CAN termination resistor on the board.

## First power-up

The cause of the V0.1 LDO failure on 12 V is not proven. Bring up 12 V on a current-limited supply and check VDD_5V before connecting anything else.

## Ordering

- `production/CAN-Sensor-Hub-v1.zip`: gerbers and drill
- `production/bom_final.xls`: BOM
- `production/positions_final.csv`: placement, with rotation offsets carried over from V0.1

Check polarity and pin 1 in the JLCPCB placement preview, especially D5-D7, C7 and U5. Their rotations have not been proven by a build.

## Known check results

- DRC: 0 unconnected, 0 schematic mismatches, 6 errors. Four are hole clearance inside the USB-C footprint, the same as V0.1. Two are thermal spokes on J5.9 and J10.3, which also connect to the inner ground plane.
- ERC: the same 3 `power_pin_not_driven` errors as V0.1.

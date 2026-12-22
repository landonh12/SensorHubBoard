# CAN Sensor Hub

A small board that connects I2C sensors and digital inputs to an FRC robot's CAN bus. Plug in Adafruit STEMMA QT or SparkFun Qwiic sensors, wire up 12 V and CAN, and the onboard STM32 reads the sensors and talks to the rest of the robot.

![Board dropping into the case and the lid closing](images/case_assembly.gif)

> **Status: V0.2 has not been fabricated, printed or tested yet.** Design checks pass apart from the items in [CHANGES-V0.2.md](CHANGES-V0.2.md#known-check-results). This repo holds hardware only, with no firmware.

## Features

- **3 I2C ports** on separate buses, with STEMMA QT / Qwiic connectors
- **2 digital I/O ports**, level-shifted to 5 V, with the same 3-pin header style as the roboRIO
- **CAN** through a TCAN1042 transceiver
- **STM32F765VGT6**: Cortex-M7, 1 MB flash, 512 KB RAM
- **16 MB QSPI flash** for logs and extra storage
- **12 V input** with reverse-polarity protection, on a tool-free WAGO lever connector
- **USB-C** for data, firmware loading and bench power. The 12 V supply switches off while USB is plugged in.
- **SWD and UART headers** for debugging
- **RESET and BOOT buttons**, a power LED and two user LEDs
- **44.5 x 43 mm**, 4 layers, all parts on the front
- **3D-printable case** held together by the three #10 screws that mount it

## Images

| Front | Back |
|---|---|
| ![Board front](images/board_front.png) | ![Board back](images/board_back.png) |
| ![Board, WAGO and USB-C side](images/board_iso_connectors.png) | ![Board, opposite corner](images/board_iso_rear.png) |

| Case front | Case, WAGO and USB-C side |
|---|---|
| ![Case front](images/case_front.png) | ![Case, WAGO and USB-C side](images/case_iso_connectors.png) |

These are renders. The WAGO, USB-C, inductor and buttons are simplified models.

## Connectors

Pins are listed in pin-number order. Pin 1 is the square pad on the through-hole connectors, and the back of the board labels the pins on all of them except SWD.

| Connector | Ref | Pins |
|---|---|---|
| Power and CAN (WAGO 2601-1104) | J12 | +12V, GND, CANH, CANL |
| I2C1, I2C2, I2C3 (JST SH, 1 mm) | J1, J2, J3 | GND, 3V3, SDA, SCL |
| DIO0, DIO1 (2.54 mm) | J10, J9 | Signal, 5V, GND |
| UART (2.54 mm, 3.3 V) | J11 | RX, TX, GND (RX and TX are named from the board's side) |
| SWD (2x5, 1.27 mm) | J5 | Cortex 10-pin layout, fits a J-Link EDU Mini |
| USB-C | J4 | USB 2.0 full speed |

- **CAN termination:** there is none on the board. Splice into the bus off-board and keep the stub short.
- **I2C pull-ups:** R20-R25 are left empty because most sensor boards have their own. Fit 4.7k if yours do not.

## Pin map

| Function | MCU pins |
|---|---|
| CAN1 RX / TX | PD0 / PD1 |
| I2C1 SCL / SDA | PB8 / PB9 |
| I2C2 SCL / SDA | PB10 / PB11 |
| I2C3 SCL / SDA | PA8 / PC9 |
| DIO0 / DIO1 | PB14 / PB15 |
| LED 2 (white) / LED 3 (green) | PD11 / PD12, on when high |
| USART1 TX / RX | PA9 / PA10 |
| USB D- / D+ | PA11 / PA12 |
| QSPI flash CLK / NCS | PB2 / PC11 |
| QSPI flash IO0-IO3 | PE7-PE10 |
| SWDIO / SWCLK | PA13 / PA14 |

The crystals are 8 MHz (HSE) and 32.768 kHz (LSE).

**Firmware notes**

- Disable USB VBUS sensing, because PA9 is used for the UART.
- Set the LSE drive to medium-high or high.

## Loading firmware

- **SWD:** connect a debug probe to J5. The case lid has to be off.
- **USB:** hold BOOT, tap RESET, then release BOOT. The STM32's built-in bootloader starts and shows up as a DFU device. Both buttons can be reached with the case closed: RESET with a pen tip, BOOT with a paperclip.

## Power

12 V goes through a reverse-polarity diode to a TPS5430 buck converter (5 V), then an AZ1117 regulator (3.3 V). The DIO ports get 5 V and the I2C ports get 3.3 V.

**First power-up:** a V0.1 board lost its 3.3 V regulator on 12 V and the cause was never proven. Start with a current-limited supply and check the 5 V rail before connecting anything else.

## Building one

**Board (JLCPCB)**

1. Upload `production/CAN-Sensor-Hub-v1.zip`. It is a 4-layer, 1.6 mm board.
2. For assembly, choose the top side and upload `production/bom_final.xls` and `production/positions_final.csv`.
3. Check rotation and pin 1 in the placement preview, especially D5-D7, C7 and U5.
4. Solder the through-hole parts by hand: J12, J9, J10, J11 and J5. Pull pin 7 out of the SWD header first, because the J-Link EDU Mini cable has that position blocked.

**Case**

1. Print `case/sensor_hub_case_base.stl` and `case/sensor_hub_case_lid.stl`. Both are already in print orientation and are designed to print without supports.
2. Drop the board onto the two pegs in the base and put the lid on.
3. Fasten it to the robot with three #10 screws, which also hold the halves together. The closed case is 17.2 mm thick.

To change the case, edit `case/sensor_hub_case.py` (needs [CadQuery](https://github.com/CadQuery/cadquery)) and run it.

## Repository layout

| Path | Contents |
|---|---|
| `CAN-Sensor-Hub-v1.kicad_*` | KiCad 9 project, schematic, board and JLCPCB design rules |
| `production/` | JLCPCB order files |
| `gerbers/` | Individual gerber and drill files |
| `case/` | Case source, STL and STEP |
| `images/` | Renders and the assembly animation |
| `lib/` | Project footprints |
| [`CHANGES-V0.2.md`](CHANGES-V0.2.md) | What changed from V0.1, and why |

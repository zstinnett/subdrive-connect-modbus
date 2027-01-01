# Register map

The main tables cover addresses read one at a time with function 03 from a SubDrive
Connect on **firmware 5.5.0**. See the [offline 5.7.0 comparison](#stock-570-comparison-offline-only)
for differences found in later firmware. The names and data types come from the drive's own parameter database
(as FE's app uses it); the **scaling was checked against a live pump cycle**. Where FE's
database gives no unit or scale, or one that can't be right, the notes say so in bold.

- Slave **1**, **19200 8N1**, function **03**. Function 04 returns exception 02.
- Registers are 16-bit. 32-bit values are two registers, **low word first**.
- **R** = read-only. **W** = writable in FE's database (listed at the end; nothing here
  writes them).
- *Example* is what this drive returned at idle (not running), raw. Run-hour counters are
  left out.
- Reading a range that includes an unmapped address can fail with exception 02 (e.g. a
  20-register read from 2030 includes 2049). 2000-2029 and 2030-2045 each read fine as one
  block.

## Configuration and control (100-1006)

| Reg | Name | Type | R/W | Example | Notes |
|---|---|---|---|---|---|
| 100 | CommMode | Enum16 | **W** | 0 | 0 = Modbus mode (default), 1 = UART mode. |
| 101 | BoardReset | UI16 | **W** | 0 | Writing 1 soft-resets the control board (FE's description). |
| 1000 | ClearFault | UI16 | **W** | 0 | Writing clears an active fault. |
| 1001 | Stbl ForcedGain | UI32 | **W** | 0 | 32-bit with 1002: forces the pressure stabilizer gain. |
| 1002 | Stbl ForcedGain (high word) | UI32 | **W** | 0 | High word of 1001. |
| 1003 | RemoteFreqMode | UI16 | **W** | 0 | Remote-frequency (manual) mode. |
| 1004 | RemoteFreqValue | UI16 | **W** | 0 | Speed in remote-frequency mode: (Hz / 240) × 32767. |
| 1005 | ForcePressSwitch | UI16 | **W** | 0 | Makes the drive act as if the pressure switch is closed. |
| 1006 | Stbl CaptureData | UI16 | **W** | 0 | Enables stabilizer data capture. |

1007 and up: exception 02.

## Live data (2000-2029)

| Reg | Name | Type | R/W | Example | Notes |
|---|---|---|---|---|---|
| 2000 | Current Fault | Enum16 | R | 0 | Fault code, table below. |
| 2001 | Motor Speed | UI16 | R | 0 | ÷10 = Hz. |
| 2002 | Modbus Proportional Gain | UI32 | R | 16384 | Stabilizer internals, 32-bit pairs (low word first); meaning not verified. |
| 2003 | Modbus Proportional Gain (high word) | UI32 | R | 4 |  |
| 2004 | Stbl PDelta | UI32 | R | 43290 |  |
| 2005 | Stbl PDelta (high word) | UI32 | R | 0 |  |
| 2006 | Stbl DiffDelta | UI32 | R | 19494 |  |
| 2007 | Stbl DiffDelta (high word) | UI32 | R | 0 |  |
| 2008 | Output Current - Red | UI16 | R | 0 | ÷10 = A. |
| 2009 | Output Current - Yellow | UI16 | R | 0 | ÷10 = A. |
| 2010 | Output Current - Black | UI16 | R | 0 | ÷10 = A. |
| 2011 | MCB Version Digits [0] | ASCII | R | 1285 | 0x0505 = 5.5. |
| 2012 | MCB Version Digits [1] (high word) | ASCII | R | 19968 |  |
| 2013 | DWB Version Digits [0] | ASCII | R | 1285 | 0x0505 = 5.5. |
| 2014 | DWB Version Digits [1] (high word) | ASCII | R | 17920 |  |
| 2015 | Drive Status | Enum16 | R | 0 | 0 standby, 1 running, 2 fault. |
| 2016 | Average Output Current | UI32 | R | 0 | ÷10 = A. |
| 2017 | Avg out pwr | UI16 | R | 0 | **Watts.** FE's database gives no unit (about 2,100 at 60 Hz, 7.1 A per phase). |
| 2018 | PFC Temperature | UI16 | R | 173 | Signed, ÷10 = °C. |
| 2019 | Inverter Temperature | UI16 | R | 249 | Signed, ÷10 = °C. |
| 2020 | DC Volt | UI16 | R | 33804 | **÷100 = V** (about 338 V on a 240 V supply). FE's database gives no unit or scale. |
| 2021 | Input Voltage (AC) | UI16 | R | 23871 | ÷100 = V. |
| 2022 | Drive On time | UI32 | R | (omitted) | UINT32 with 2023, low word first. **Seconds** (counts 1/s while powered); FE's database gives no unit. |
| 2023 | Drive On time (high word) | UI32 | R | (omitted) |  |
| 2024 | Motor On time | UI32 | R | (omitted) | UINT32 with 2025, low word first. **Seconds**, counting only while the motor runs; FE's database gives no unit. |
| 2025 | Motor On time (high word) | UI32 | R | (omitted) |  |
| 2026 | System Pressure | I16 | R | 6046 | Signed, ÷100 = psi. |
| 2027 | Modbus Cut In Pressure | UI16 | **W** | 4000 | ÷100 = psi. FE names it the Modbus cut-in pressure; how it is used was not verified. |
| 2028 | Proportional Gain | UI16 | **W** | 70 | PI proportional gain. |
| 2029 | Integration Time | UI16 | **W** | 10 | ÷10 = s. |

## Settings and motor nameplate (2030-2048)

| Reg | Name | Type | R/W | Example | Notes |
|---|---|---|---|---|---|
| 2030 | bump pressure level | UI16 | **W** | 2 | Bump pressure level, %. |
| 2032 | bump timeout | UI8 | **W** | 10 | Bump duration, s. |
| 2033 | Sleep Check Time | UI16 | **W** | 10 | Sleep check time, s. |
| 2034 | delay to sleep | UI8 | **W** | 6 | Delay to sleep after a bump, s. |
| 2036 | Modbus Minimum Frequency | UI16 | R | 30 | Hz. |
| 2037 | Modbus Maximum Frequency | UI16 | R | 60 | Hz. |
| 2038 | Motor Type | Enum8 | R | 1 | 0 none, 1 induction, 2 MagForce. |
| 2039 | Motor Max Voltage | UI16 | R | 2299 | ÷10 = V. |
| 2040 | Motor Nominal Frequency | UI16 | R | 600 | **÷10 = Hz.** FE's database says ×1 Hz, but a 60 Hz motor reads 600. |
| 2041 | Motor Max Amps | UI16 | R | 80 | ÷10 = A. |
| 2042 | Motor Lq | UI16 | R | 0 | ÷10000 = mH. Reads 0 here. |
| 2043 | Motor Ld | UI16 | R | 0 | ÷10000 = mH. Reads 0 here. |
| 2044 | Motor Rs | UI16 | R | 0 | ÷1000 = mΩ. Reads 0 here. |
| 2045 | Motor Load Current | UI16 | R | 81 | ÷10 = A. |
| 2048 | Output Power | UI16 | R | 0 | **Watts.** FE's database says kW, but it reads about 2,100 at 60 Hz on a 240 V, 8 A drive. Updates more slowly than 2017. |

Not in FE's map but answering: 2031 (read 6), 2035 (0), 2046 (60), 2047 (30). Meaning unknown.
2049: exception 02.

## Status (2015)

| Value | Meaning |
|---|---|
| 0 | Standby |
| 1 | Running |
| 2 | Fault |

## Fault codes (2000)

One code at a time (not a bitmask). Descriptions from FE's database, shortened; "not
implemented" is FE's own note.

| Code | Fault |
|---|---|
| 0 | No fault |
| 1 | Underload |
| 2 | Undervoltage |
| 3 | Overload (locked pump) |
| 4 | Mis-wire |
| 5 | Open phase |
| 6 | Short circuit |
| 7 | Over temperature |
| 8 | Over pressure |
| 9 | Power board (PCB) fault |
| 10 | Deadhead (marked not implemented) |
| 11 | Over current (marked not implemented) |
| 12 | Over voltage |
| 13 | Dry run (marked not implemented) |
| 14 | Broken pipe: full speed for 10 min without reaching setpoint |
| 15 | Imbalanced phase |
| 16 | Ground fault |
| 17 | Inverter temperature sensor |
| 18 | PFC temperature sensor |
| 19 | Internal communication between boards |
| 20 | Not used |
| 21 | Not used |
| 22 | Control board fault |
| 23 | Main board startup (marked not implemented) |
| 24 | Invalid DIP switch setting |
| 25 | Wet floor (moisture sensor) |
| 26 | Aux input |
| 27 | Pressure transducer missing |
| 28 | Real-time clock |
| 41 | Alternator: sensor mismatch |
| 42 | Alternator: firmware mismatch |
| 43 | Alternator: communication lost |
| 44 | Alternator: not configured for duplex |
| 45 | Alternator: demand not met |
| 99 | Demo timeout |

## Writable registers

FE's database marks these writable. None were written or tested here; the descriptions are
FE's. **Use at your own risk** (see the disclaimer in the README).

| Reg | What |
|---|---|
| 100 | Comm mode: 0 Modbus, 1 UART |
| 101 | Board reset (write 1) |
| 1000 | Clear active fault |
| 1001 | Force stabilizer gain (32-bit with 1002) |
| 1002 | High word of 1001 |
| 1003 | Remote-frequency mode |
| 1004 | Remote frequency: (Hz / 240) × 32767 |
| 1005 | Force pressure switch |
| 1006 | Stabilizer data capture |
| 2027 | Modbus cut-in pressure, ÷100 psi |
| 2028 | PI proportional gain |
| 2029 | PI integration time, ÷10 s |
| 2030 | Bump pressure level, % |
| 2032 | Bump duration, s |
| 2033 | Sleep check time, s |
| 2034 | Delay to sleep, s |

## A pump cycle, for checking your scaling

Sampled every 5 s while a tap was opened and closed (values already scaled):

| t | Status | Speed Hz | Current A (R, Y, B) | Power W | Pressure psi |
|---|---|---|---|---|---|
| 0 s | Standby | 0 | 0 | 0 | 55.8 |
| 11 s | Running | 19.3 | 2.6, 2.6, 2.6 | 217 | 54.8 |
| 16 s | Running | 59.9 | 7.2, 7.0, 7.1 | 2027 | 57.3 |
| 26-76 s | Running | 40-59 | 3.3-7.1 | 470-2150 | ~60 (holding setpoint) |
| 81 s | Standby | 0 | 0 | 0 | 60.3, settling over 30 s |

The on-time counters (2022, 2024) advanced 1 per second over the same window, the motor
one only while running.

## Stock 5.7.0 comparison (offline only)

The observations below come from the E and F display applications in the
original Franklin Electric 5.7.0 package, using static analysis and selected
firmware routines run in an ARM emulator with synthetic inputs. The live
5.5.0 results above still apply to the tested drive. No 5.7.0 hardware was
tested. E and F are image IDs. A firmware version alone does not identify
the display.

| Holding registers | E display | F display |
|---|---|---|
| Main block | 2000-2048 | 2000-2080 |
| 2031 | Separate field, default 6 in the test | Same field as 2030 |
| 2035 | Same source as 2001 | Same source as 2001 |
| 2046 / 2047 | Mirror maximum 2037 / minimum 2036 | Same as E |
| 2017 / 2048 | Separate power sources | Both return the 2017 source |
| 2079 / 2080 | Outside the map | Output frequency and phase A output voltage according to the diagnostic formatter |

Keep the existing read sizes for unknown units. A request extending past the
end of a supported block can fail as a whole. For a field comparison, the
most useful observations would be 2035 versus 2001 during a ramp, 2046/2047
versus 2037/2036, and whether the high words of the time counters advance.
The 5.7.0 diagnostic formatter calls the source of 2001 “Demand”. The source
of 2079 is separate. Its scaling still needs a live check.

**Time counters (2022-2025).** With a simulated powered-time value of
65,536, E returned low/high words `0, 1`, while F returned `0, 0`. The F
getter also lost the upper word of motor time and the three stabilizer
pairs at 2002-2007. If a unit behaves this way and counts seconds, a
decrease after 18 h 12 min 16 s could be a rollover. Avoid treating a
decrease alone as a power cycle or applying a correction to all versions.

**Identifying a drive.** The 5.7.0 F routines omitted both board letters
from 2011-2014 in emulation. For a report, the Power Board SW and Control
Board SW fields from a USB diagnostic report can help identify the pair.
Share only those fields and the relevant readings. A complete log can
include the serial number and network name.

See the [stock register map](https://github.com/mattmon/subdrive-connect-unleashed/blob/aae31f66288f2fedb16deee8c29264a0cd4ef78b/data/SubDrive-Modbus.csv)
and [emulation results](https://github.com/mattmon/subdrive-connect-unleashed/blob/aae31f66288f2fedb16deee8c29264a0cd4ef78b/docs/verification.md).
The comparison here uses only stock addresses.

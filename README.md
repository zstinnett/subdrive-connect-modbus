# subdrive-connect-modbus

Read a **Franklin Electric SubDrive Connect** well-pump drive over **Modbus RTU**: pressure,
motor speed, currents, power, voltages, temperatures, status, fault and run hours.

The drive's Modbus port isn't documented for this use. This repo is the legwork: how to wire
it, what it answers, and every register in its map **read from a real drive**, with the
scaling checked against a live pump cycle.

> **Disclaimer.** This is an undocumented interface, worked out by measuring one drive. It
> is provided as is, with no warranty: you use it at your own risk, and nobody here is
> responsible if you damage your drive, pump or plumbing. Writing to the drive can change
> how it runs your pump. Not affiliated with or endorsed by Franklin Electric; "SubDrive"
> and "SubDrive Connect" are their trademarks.

## Tested on

- SubDrive Connect, **firmware 5.5.0** on both boards (registers 2011 and 2013 read `0x0505`).
  This is older firmware; nothing here has been tested on later releases, and they may
  change the map. Reports from other versions are welcome.
- A single drive (not a duplex alternator pair), induction motor, US 240 V supply.

## Quick start

1. **Wire it** ([docs/wiring.md](docs/wiring.md)): the drive's **ALTERNATOR** terminal **A** and
   **B** to your RS-485 adapter's A and B. **Do not connect the +24 V pin.** Power the drive
   off and wait 5 minutes before opening it.
2. **Find it:** `python3 tools/mbprobe.py /dev/ttyUSB0` scans for the drive and prints its
   status and pressure. Expected: slave **1**, **19200 8N1**.
3. **Read it:** `python3 tools/mbprobe.py /dev/ttyUSB0 dump` prints every register, scaled.
4. **Log it:** [telegraf/subdrive.conf](telegraf/subdrive.conf) is a read-only telegraf
   input. Optional Grafana dashboard: [grafana/pump.json](grafana/pump.json).

## The connection

| | |
|---|---|
| Port | ALTERNATOR terminal, A/B (RS-485, 2-wire) |
| Protocol | Modbus RTU |
| Slave address | 1 |
| Serial | 19200 baud, 8 data bits, no parity, 1 stop bit |
| Functions | **03** (read holding registers) answers. **04** returns exception 02 |
| Reads | About 0.36-0.41 s per request whatever its size, so read in blocks (2000-2029 in one request), not register by register. One master at a time: a second poller on the same bus collides |

The full map, with types, scaling, live example values, and notes where the manufacturer's
database gives no unit or a wrong one: **[docs/registers.md](docs/registers.md)**.

## How we use it

We collect it with telegraf (the config in [telegraf/](telegraf/)) every 10 seconds and
send it to VictoriaMetrics. Any Modbus master works: the registers are the useful part.

## Not here (yet)

- **Home Assistant.** Not tested, so not included. With the map in docs/registers.md, HA's
  built-in Modbus integration or ESPHome should only need the register list. Contributions
  welcome, but please test them on a drive.
- **Writing.** Everything here only reads. The writable registers are listed in
  docs/registers.md; using them is up to you.

## Checks

`python3 tools/check.py`: the files parse, the dashboard uses its datasource
variable, and the probe tool can only send read functions.

## License

MIT, see [LICENSE](LICENSE).

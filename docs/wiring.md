# Wiring

The drive's **ALTERNATOR** terminal is a 3-pin RS-485 port meant for linking two drives in
duplex (alternating) mode. It is also a Modbus RTU slave.

| ALTERNATOR pin | Connect to |
|---|---|
| A | RS-485 adapter A (sometimes D+ / Data+) |
| B | RS-485 adapter B (sometimes D- / Data-) |
| +24 V | **Nothing.** Leave it unconnected; it's for powering the partner drive's side |

- **Power off first.** The drive holds dangerous voltage after power is removed: switch it off
  and wait at least 5 minutes before opening the cover.
- **No reply? Swap A and B.** Vendors disagree on which line is which.
- **Cable:** a twisted pair. Short runs need no termination resistor.
- **Bus:** the drive is happy on its own bus. Sharing an RS-485 bus with other Modbus
  devices should work at the same settings (19200 8N1) as long as no other device is
  address 1, but that was not tested.
- **Duplex:** a drive configured for a duplex partner uses this port to talk to it; don't
  add a master to that bus. On a single drive, attaching a master raised no fault (fault 44
  "Altcomm Not Expected" never appeared).

Any RS-485 adapter should work: USB-RS485 dongles, RS-485 HATs, PLC or gateway serial ports.
We used an industrial gateway's RS-485 port.

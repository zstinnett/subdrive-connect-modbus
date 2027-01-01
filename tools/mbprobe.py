#!/usr/bin/env python3
"""Find and read a Franklin Electric SubDrive Connect over Modbus RTU. READ-ONLY.

Linux, Python 3 standard library only (termios). It sends function 03 and 04
requests and nothing else: no function in this file can write to the drive.

  mbprobe.py /dev/ttyUSB0          scan addresses 1-10 at 9600/19200/38400 baud,
                                   parity N/E, and report what answers
  mbprobe.py /dev/ttyUSB0 dump     read the full map at slave 1, 19200 8N1,
                                   scaled (docs/registers.md)
  mbprobe.py /dev/ttyUSB0 dump --slave 3 --baud 9600 --parity E
"""
import argparse, os, struct, sys, termios, time

READ_FUNCTIONS = (3, 4)  # the only function codes this tool will ever send
BAUD = {9600: termios.B9600, 19200: termios.B19200, 38400: termios.B38400}


def crc16(data):
    c = 0xFFFF
    for x in data:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return struct.pack('<H', c)


class Port:
    def __init__(self, dev, baud, parity):
        self.fd = os.open(dev, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        a = termios.tcgetattr(self.fd)
        a[0] = a[1] = a[3] = 0
        a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
        if parity in 'EO':
            a[2] |= termios.PARENB | (termios.PARODD if parity == 'O' else 0)
        a[4] = a[5] = BAUD[baud]
        termios.tcsetattr(self.fd, termios.TCSANOW, a)
        termios.tcflush(self.fd, termios.TCIOFLUSH)

    def read(self, slave, fc, start, count, wait=1.0, tries=3):
        """A read request, retried. Returns (words, None) or (None, error text).
        The drive takes about 0.35-0.4 s to answer any read."""
        for _ in range(tries):
            words, err = self._read_once(slave, fc, start, count, wait)
            if words is not None or err.startswith('exception'):
                return words, err
            time.sleep(0.2)
        return words, err

    def _read_once(self, slave, fc, start, count, wait):
        if fc not in READ_FUNCTIONS:
            raise ValueError('read-only tool: function %d refused' % fc)
        time.sleep(0.05)
        termios.tcflush(self.fd, termios.TCIFLUSH)
        req = bytes([slave, fc]) + struct.pack('>HH', start, count)
        os.write(self.fd, req + crc16(req))
        buf, t0 = b'', time.time()
        while time.time() - t0 < wait:
            try:
                buf += os.read(self.fd, 256)
                if len(buf) >= 5 + 2 * count or (len(buf) >= 5 and buf[1] & 0x80):
                    break
            except BlockingIOError:
                time.sleep(0.005)
        if len(buf) < 5:
            return None, 'no reply'
        if crc16(buf[:-2]) != buf[-2:]:
            return None, 'garbled reply (probably the wrong baud or parity)'
        if buf[1] & 0x80:
            return None, 'exception %d' % buf[2]
        return list(struct.unpack('>%dH' % (buf[2] // 2), buf[3:3 + buf[2]])), None

    def close(self):
        os.close(self.fd)


def s16(v):
    return v - 65536 if v > 32767 else v


STATUS = {0: 'Standby', 1: 'Running', 2: 'Fault'}
FAULTS = {0: 'none', 1: 'underload', 2: 'undervoltage', 3: 'overload', 4: 'mis-wire',
          5: 'open phase', 6: 'short circuit', 7: 'over temperature', 8: 'over pressure',
          9: 'power board', 12: 'over voltage', 14: 'broken pipe', 15: 'imbalanced phase',
          16: 'ground fault', 17: 'inverter temp sensor', 18: 'PFC temp sensor',
          19: 'internal comms', 22: 'control board', 24: 'invalid DIP switch',
          25: 'wet floor', 26: 'aux input', 27: 'transducer missing', 28: 'real-time clock',
          41: 'alt sensor mismatch', 42: 'alt firmware mismatch', 43: 'alt comms lost',
          44: 'alt not expected', 45: 'alt demand not met', 99: 'demo timeout'}


def scan(dev):
    found = 0
    for baud in (19200, 9600, 38400):
        for parity in 'NE':
            p = Port(dev, baud, parity)
            for slave in range(1, 11):
                w, err = p.read(slave, 3, 2015, 1, wait=0.6, tries=1)
                if w is not None:
                    pr, _ = p.read(slave, 3, 2026, 1)
                    psi = '%.2f psi' % (s16(pr[0]) / 100) if pr else '?'
                    print('found: slave %d, %d 8%s1, status %s, pressure %s'
                          % (slave, baud, parity, STATUS.get(w[0], w[0]), psi))
                    found += 1
                elif err != 'no reply':
                    print('slave %d, %d 8%s1: %s' % (slave, baud, parity, err))
            p.close()
    if not found:
        print('nothing answered: check A/B (try swapping), the port, and that the drive is on')


def board_version(first, second):
    """Decode major/minor and patch/optional board ID from two holding registers."""
    version = '%d.%d.%d' % (first & 255, first >> 8, second & 255)
    board = second >> 8
    return version + '.' + chr(board) if 65 <= board <= 90 else version


def dump(dev, slave, baud, parity):
    p = Port(dev, baud, parity)
    live, err = p.read(slave, 3, 2000, 30)
    if live is None:
        sys.exit('read 2000-2029 failed: ' + err)
    cfg, err2 = p.read(slave, 3, 2030, 16)
    mode, _ = p.read(slave, 3, 100, 1)
    p.close()
    r = lambda a: live[a - 2000]
    u32 = lambda a: r(a) | r(a + 1) << 16
    rows = [
        ('Status (2015)', STATUS.get(r(2015), r(2015))),
        ('Fault (2000)', '%d %s' % (r(2000), FAULTS.get(r(2000), ''))),
        ('Motor speed (2001)', '%.1f Hz' % (r(2001) / 10)),
        ('Current R/Y/B (2008-2010)', '%.1f / %.1f / %.1f A' % (r(2008) / 10, r(2009) / 10, r(2010) / 10)),
        ('Current avg (2016)', '%.1f A' % (r(2016) / 10)),
        ('Output power (2017)', '%d W' % r(2017)),
        ('PFC / inverter temp (2018/2019)', '%.1f / %.1f C' % (s16(r(2018)) / 10, s16(r(2019)) / 10)),
        ('DC bus (2020)', '%.2f V' % (r(2020) / 100)),
        ('Input voltage (2021)', '%.2f V' % (r(2021) / 100)),
        ('Drive on-time (2022)', '%d s (%.1f days)' % (u32(2022), u32(2022) / 86400)),
        ('Motor on-time (2024)', '%d s (%.1f h)' % (u32(2024), u32(2024) / 3600)),
        ('System pressure (2026)', '%.2f psi' % (s16(r(2026)) / 100)),
        ('Cut-in pressure (2027)', '%.2f psi' % (r(2027) / 100)),
        ('Power firmware (2011-2012)', board_version(r(2011), r(2012))),
        ('Display firmware (2013-2014)', board_version(r(2013), r(2014))),
        ('Comm mode (100)', {0: 'Modbus', 1: 'UART'}.get(mode[0], mode[0]) if mode else '?'),
    ]
    if cfg:
        c = lambda a: cfg[a - 2030]
        rows += [
            ('Min / max Hz (2036/2037)', '%d / %d' % (c(2036), c(2037))),
            ('Motor type (2038)', {0: 'none', 1: 'induction', 2: 'MagForce'}.get(c(2038), c(2038))),
            ('Motor max V / nominal Hz (2039/2040)', '%.1f V / %.1f Hz' % (c(2039) / 10, c(2040) / 10)),
            ('Motor max A / load A (2041/2045)', '%.1f / %.1f A' % (c(2041) / 10, c(2045) / 10)),
        ]
    else:
        rows.append(('2030-2045', err2))
    w = max(len(k) for k, _ in rows)
    for k, v in rows:
        print(k.ljust(w), v)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port')
    ap.add_argument('mode', nargs='?', default='scan', choices=['scan', 'dump'])
    ap.add_argument('--slave', type=int, default=1)
    ap.add_argument('--baud', type=int, default=19200, choices=sorted(BAUD))
    ap.add_argument('--parity', default='N', choices=['N', 'E', 'O'])
    a = ap.parse_args()
    if a.mode == 'scan':
        scan(a.port)
    else:
        dump(a.port, a.slave, a.baud, a.parity)


if __name__ == '__main__':
    main()

from smbus2 import SMBus
from time import sleep

ADDR = 0x27
bus = SMBus(0)

# Type B 핀맵 (중국산 I2C 1602 최다)
D4 = 0x01
D5 = 0x02
D6 = 0x04
D7 = 0x08
BL = 0x10
E  = 0x20
RS = 0x80

def write(v):
    bus.write_byte(ADDR, v | BL)

def pulse(v):
    write(v | E)
    sleep(0.002)
    write(v & ~E)
    sleep(0.002)

def send(val, mode):
    hi = (val >> 4) & 0x0F
    lo = val & 0x0F

    pulse(mode |
          (hi & 1)*D4 |
          ((hi>>1)&1)*D5 |
          ((hi>>2)&1)*D6 |
          ((hi>>3)&1)*D7)

    pulse(mode |
          (lo & 1)*D4 |
          ((lo>>1)&1)*D5 |
          ((lo>>2)&1)*D6 |
          ((lo>>3)&1)*D7)

def cmd(c):
    send(c, 0)

def char(c):
    send(ord(c), RS)

def init():
    sleep(0.05)
    cmd(0x33)
    cmd(0x32)
    cmd(0x28)
    cmd(0x0C)
    cmd(0x06)
    cmd(0x01)
    sleep(0.02)

def write_line(txt, line):
    cmd(0x80 if line == 0 else 0xC0)
    for c in txt.ljust(16):
        char(c)

# 실행
init()
write_line("Orange Pi 3", 0)
write_line("LCD 1602 OK", 1)
from smbus2 import SMBus
from time import sleep

# ---------- 설정 ----------
BUS  = 0
ADDR = 0x27

# PCF8574 비트 매핑 (가장 흔한 타입)
BL = 0x08      # Backlight
E  = 0x04      # Enable
RS = 0x01      # Register Select

D4 = 0x10
D5 = 0x20
D6 = 0x40
D7 = 0x80

bus = SMBus(BUS)

# ---------- 저수준 ----------
def write(val):
    bus.write_byte(ADDR, val | BL)

def pulse(val):
    write(val | E)
    sleep(0.001)
    write(val & ~E)
    sleep(0.002)

def send4(nib, mode):
    data = mode
    if nib & 0x01: data |= D4
    if nib & 0x02: data |= D5
    if nib & 0x04: data |= D6
    if nib & 0x08: data |= D7
    pulse(data)

def send(byte, mode):
    send4(byte >> 4, mode)
    send4(byte & 0x0F, mode)

def cmd(c):
    send(c, 0)

def char(c):
    send(ord(c), RS)

# ---------- LCD 초기화 ----------
sleep(0.1)

send4(0x03, 0)
sleep(0.01)
send4(0x03, 0)
sleep(0.01)
send4(0x03, 0)
sleep(0.01)
send4(0x02, 0)   # 4bit 모드 진입

cmd(0x28)  # 4bit / 2라인 / 5x8
cmd(0x0C)  # Display ON, Cursor OFF
cmd(0x06)  # Entry mode
cmd(0x01)  # Clear
sleep(0.02)

# ---------- 출력 ----------
cmd(0x80)  # 1행
for c in "HELLO ORANGEPI":
    char(c)

cmd(0xC0)  # 2행
for c in "LCD 1602 OK":
    char(c)

bus.close()
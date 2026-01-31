from smbus2 import SMBus
from time import sleep

bus = SMBus(0)
ADDR = 0x27

BL = 0x08
E  = 0x04

def w(v):
    bus.write_byte(ADDR, v | BL)

def pulse(v):
    w(v | E)
    sleep(0.002)
    w(v & ~E)
    sleep(0.005)

# LCD가 이해하는 최소 시퀀스
sleep(0.1)

# 8bit 초기화 흉내
pulse(0x03)
sleep(0.01)
pulse(0x03)
sleep(0.01)
pulse(0x03)
sleep(0.01)
pulse(0x02)   # 4bit 진입

# Display ON + Cursor ON + Blink ON (0x0F)
pulse(0x00)
pulse(0x0F)

bus.close()
print("커서 ON 명령 전송 완료")
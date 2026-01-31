from smbus2 import SMBus
from time import sleep

bus = SMBus(0)
ADDR = 0x27
BL = 0x08
E  = 0x04   # ← ENABLE (지금까지 반응 있던 값으로 수정)

CANDIDATES = [0x01,0x02,0x10,0x20,0x40,0x80]

def pulse(val):
    bus.write_byte(ADDR, val | E | BL)
    sleep(0.001)
    bus.write_byte(ADDR, val | BL)
    sleep(0.1)

print("RS 비트 테스트")

for rs in CANDIDATES:
    print(f"RS = {hex(rs)}")
    for _ in range(8):
        pulse(rs)
    input("글자/커서 이동 보이면 Enter")

bus.close()
from smbus2 import SMBus
from time import sleep

bus = SMBus(0)
ADDR = 0x27

BL = 0x08   # 네가 말한 값
CANDIDATES = [0x01,0x02,0x04,0x10,0x20,0x40,0x80]

print("ENABLE 수동 테스트 (LCD 깜빡임 확인)")

for e in CANDIDATES:
    print(f"Testing ENABLE = {hex(e)}")
    for _ in range(5):
        bus.write_byte(ADDR, BL | e)
        sleep(0.2)
        bus.write_byte(ADDR, BL)
        sleep(0.2)
    input("LCD 반응 있었으면 Enter")

bus.close()
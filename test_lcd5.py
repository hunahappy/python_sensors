from smbus2 import SMBus
from time import sleep

bus = SMBus(0)
ADDR = 0x27

BL = 0x08
E  = 0x04   # 지금까지 반응 있던 ENABLE

CANDIDATES = [0x01,0x02,0x10,0x20,0x40,0x80]

def write(val):
    bus.write_byte(ADDR, val | BL)

def pulse(val):
    write(val | E)
    sleep(0.001)
    write(val & ~E)
    sleep(0.002)

def send4(n):
    pulse(n)

print("RS 테스트: 커서가 다시 나타나는 비트를 찾으세요")

for rs in CANDIDATES:
    print(f"Testing RS = {hex(rs)}")
    # Cursor ON (0x0E)
    send4(0x00)
    send4(0x0E | rs)
    sleep(1)

    ans = input("커서가 나타났나요? (y/n): ")
    if ans.lower() == 'y':
        print(f"\n✅ RS 비트 확정: {hex(rs)}")
        break

bus.close()
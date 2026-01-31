import smbus2
import time

# I2C 버스 번호 (Orange Pi 센서용)
BUS_NUMBER = 0
BH1750_ADDR = 0x23

# 명령어 모드
CONT_HIRES_MODE = 0x10

bus = smbus2.SMBus(BUS_NUMBER)

def read_bh1750():
    # 센서에 측정 명령 보내기
    bus.write_byte(BH1750_ADDR, CONT_HIRES_MODE)
    time.sleep(0.18)  # High-Res 모드 120~180ms 대기

    # 2바이트 읽기
    data = bus.read_i2c_block_data(BH1750_ADDR, 0x00, 2)
    # Lux 계산
    lux = ((data[0] << 8) | data[1]) / 1.2
    return round(lux, 2)

# 테스트 루프
if __name__ == "__main__":
    while True:
        try:
            lux = read_bh1750()
            print(f"조도: {lux} lx")
        except Exception as e:
            print("센서 읽기 오류:", e)
        time.sleep(1)
import smbus2
import time

# I2C 버스 (센서용)
BUS_NUMBER = 0
AHT20_ADDR = 0x38

bus = smbus2.SMBus(BUS_NUMBER)

def read_aht20():
    # 측정 명령
    bus.write_i2c_block_data(AHT20_ADDR, 0xAC, [0x33, 0x00])
    time.sleep(0.12)  # 120ms 대기, 센서 안정용

    # 데이터 읽기 6바이트
    data = bus.read_i2c_block_data(AHT20_ADDR, 0x00, 6)

    # 습도 계산
    raw_humi = ((data[1] << 16) | (data[2] << 8) | data[3]) >> 4
    humidity = raw_humi * 100 / 1048576

    # 온도 계산
    raw_temp = ((data[3] & 0x0F) << 16) | (data[4] << 8) | data[5]
    temperature = raw_temp * 200 / 1048576 - 50

    return round(temperature, 5), round(humidity, 5)

# 테스트 루프
if __name__ == "__main__":
    while True:
        try:
            temp, humi = read_aht20()
            print(f"온도: {temp} °C, 습도: {humi} %")
        except Exception as e:
            print("센서 읽기 오류:", e)

        time.sleep(2)  # 2초마다 측정
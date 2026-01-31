import smbus2
import time
import psycopg2
import json

from psycopg2.extras import Json

import asyncio
import telegram

from smbus2 import SMBus, i2c_msg
from time import sleep

# ---------- 설정 ----------
BUS  = 2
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
# def write(val):
#     bus.write_byte(ADDR, val | BL)

# def pulse(val):
#     write(val | E)
#     sleep(0.001)
#     write(val & ~E)
#     sleep(0.002)

# def send4(nib, mode):
#     data = mode
#     if nib & 0x01: data |= D4
#     if nib & 0x02: data |= D5
#     if nib & 0x04: data |= D6
#     if nib & 0x08: data |= D7
#     pulse(data)

# def send(byte, mode):
#     send4(byte >> 4, mode)
#     send4(byte & 0x0F, mode)

# def cmd(c):
#     send(c, 0)

# def char(c):
#     send(ord(c), RS)

# # ---------- LCD 초기화 ----------
# sleep(0.1)

# send4(0x03, 0)
# sleep(0.01)
# send4(0x03, 0)
# sleep(0.01)
# send4(0x03, 0)
# sleep(0.01)
# send4(0x02, 0)   # 4bit 모드 진입

# cmd(0x28)  # 4bit / 2라인 / 5x8
# cmd(0x0C)  # Display ON, Cursor OFF
# cmd(0x06)  # Entry mode
# cmd(0x01)  # Clear
# sleep(0.01)

# #############################################################################################################

BOT_TOKEN = '7986130191:AAGdCi8hmB5-qHPh0sLHULo-G2sA_aQYRRg' # simsimplant
CHAT_ID = '8507801778'      # 2. 메시지를 보낼 채팅 ID를 입력하세요.

async def send_telegram_message(bot_token, chat_id, message):
    """텔레그램 봇을 사용하여 메시지를 보냅니다."""
    try:
        bot = telegram.Bot(token=bot_token)
        await bot.send_message(chat_id=chat_id, text=message)
    except Exception as e:
        print(f"메시지 전송 중 오류 발생: {e}")

#############################################################################################################

# I2C 버스 (센서용)
BUS_NUMBER = 0

# 온습도
AHT20_ADDR = 0x38
# 광
BH1750_ADDR = 0x23

bus = smbus2.SMBus(BUS_NUMBER)

def read_aht20():
    # Soft reset
    bus.write_byte(AHT20_ADDR, 0xBA)
    time.sleep(0.05)

    # Init
    bus.write_i2c_block_data(AHT20_ADDR, 0xBE, [0x08, 0x00])
    time.sleep(0.05)

    bus.write_i2c_block_data(AHT20_ADDR, 0xAC, [0x33, 0x00])
    time.sleep(0.12)

    # RAW read (no command)
    read = i2c_msg.read(AHT20_ADDR, 6)
    bus.i2c_rdwr(read)
    data = list(read)

    if data[0] & 0x80:
        print("still busy", data)
        time.sleep(1)

    raw_h = (data[1]<<12) | (data[2]<<4) | (data[3]>>4)
    raw_t = ((data[3]&0x0F)<<16) | (data[4]<<8) | data[5]

    hum = raw_h * 100 / (1<<20)
    temp = raw_t * 200 / (1<<20) - 50

    return round(temp, 2), round(hum, 2)


def read_bh1750():
    CONT_HIRES_MODE = 0x10

    # 센서에 측정 명령 보내기
    bus.write_byte(BH1750_ADDR, CONT_HIRES_MODE)
    time.sleep(0.18)  # High-Res 모드 120~180ms 대기

    # 2바이트 읽기
    data = bus.read_i2c_block_data(BH1750_ADDR, 0x00, 2)
    # Lux 계산
    lux = ((data[0] << 8) | data[1]) / 1.2
    return round(lux, 2)

def insert_postgresql():
    """PostgreSQL 데이터베이스에 연결하고 버전을 출력합니다."""
    conn = None
    try:
        # 연결 정보 (자신의 환경에 맞게 수정)
        conn = psycopg2.connect(
            dbname="spdb",
            user="sp",
            password="sp_password",
            host="127.0.0.1",
            port="5432"
        )

        # 커서 생성
        cur = conn.cursor()

        temp, humi = read_aht20()
        # lux = read_bh1750()
        lux = 0

        sensors_data = {"온도": temp, "습도": humi, "조도": lux}
        
        print(sensors_data)

        # cur.execute(
        #     "INSERT INTO 센서데이터 (데이터) VALUES (%s)",
        #     (Json(sensors_data),)
        # )

        # conn.commit()

        # LCD에 출력
        # str_line = f"{temp} C, {humi} %"
        # cmd(0x80)  # 1행
        # for c in str_line:
        #     char(c)

        # str_line = f"{lux} lx"
        # cmd(0xC0)  # 2행
        # for c in str_line:
        #     char(c)

        # asyncio.run(send_telegram_message(BOT_TOKEN, CHAT_ID, json.dumps(sensors_data, ensure_ascii=False)))
        # 커서 닫기
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        # asyncio.run(send_telegram_message(BOT_TOKEN, CHAT_ID, error))
        print(error)
    finally:
        if conn is not None:
            conn.close()

# 테스트 루프
if __name__ == "__main__":
    try:
        insert_postgresql()
        
    except Exception as error:
        # asyncio.run(send_telegram_message(BOT_TOKEN, CHAT_ID, error))
        print("센서 입력 오류:", error)

    bus.close()    


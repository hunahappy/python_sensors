import time
import psycopg
from psycopg.rows import dict_row
from smbus2 import SMBus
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
sleep(0.01)

##############################################################################################

PG_CONN = "postgresql://sp:sp_password@127.0.0.1:5432/spdb"

def get_latest_sensor_data():
    """
    최신 온도/습도/조도 1건 반환
    return: (temperature, humidity, lux, ts)
    """
    query = """
        SELECT
            ts,
            to_char(ts, 'HH24:MI') AS 시간,
            데이터->>'온도' AS 온도,
            데이터->>'습도' AS 습도,
            데이터->>'조도' AS 조도
        FROM 센서데이터
        WHERE ts >= now() - interval '1 day'
        ORDER BY ts DESC
        LIMIT 1
    """

    with psycopg.connect(PG_CONN, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            row = cur.fetchone()

            if row is None:
                return None

            return (
                float(row["온도"]),
                float(row["습도"]),
                float(row["조도"]),
                row["시간"],
                row["ts"]
            )
        
def lcd_print(line1="", line2="", i2c_bus=2, i2c_addr=0x27):

    str_line = line1[:16]
    cmd(0x80)  # 1행
    for c in str_line:
        char(c)

    str_line = line2[:16]
    cmd(0xC0)  # 2행
    for c in str_line:
        char(c)



data_c = get_latest_sensor_data()

line_1 = "T:{}, H:{}".format(data_c[0], data_c[1]) 
line_2 = "L:{}  {}".format(data_c[2], data_c[3]) 

lcd_print(line_1, line_2)

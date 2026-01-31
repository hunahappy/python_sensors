from RPLCD.i2c import CharLCD
import time
import psycopg
from psycopg.rows import dict_row

PG_CONN = "postgresql://sp:sp_password@127.0.0.1:5432/spdb"

def get_latest_sensor_data():
    """
    최신 온도/습도/조도 1건 반환
    return: (temperature, humidity, lux, ts)
    """
    query = """
        SELECT
            ts,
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
                row["ts"]
            )
        
def lcd_print(line1="", line2="", 
              i2c_bus=2, i2c_addr=0x27):
    """
    1602 LCD에 문자열 출력
    line1: 첫 줄 (최대 16자)
    line2: 두 번째 줄 (최대 16자)
    """

    lcd = CharLCD(
        i2c_expander='PCF8574',
        address=i2c_addr,
        port=i2c_bus,
        cols=16,
        rows=2,
        charmap='A02',
        auto_linebreaks=False
    )

    lcd.clear()

    lcd.cursor_pos = (0, 0)
    lcd.write_string(line1[:16])

    lcd.cursor_pos = (1, 0)
    lcd.write_string(line2[:16])


data_c = get_latest_sensor_data()

line_1 = "T:{}, H:{}".format(data_c[0], data_c[1]) 
line_2 = "L:{}".format(data_c[2]) 

lcd_print(line_1, line_2)

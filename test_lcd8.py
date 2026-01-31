from RPLCD.i2c import CharLCD
import time

lcd = CharLCD(
    i2c_expander='PCF8574',
    address=0x27,      # i2cdetect 결과에 맞게
    port=2,            # 🔥 i2c-2
    cols=16,
    rows=2,
    dotsize=8,
    auto_linebreaks=True
)

lcd.backlight_enabled = True
lcd.clear()
lcd.write_string("Hello OrangePi")
lcd.crlf()
lcd.write_string("I2C-2 LCD")

time.sleep(10)
lcd.clear()
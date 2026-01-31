from smbus2 import SMBus, i2c_msg
import time

bus = SMBus(2)
AHT20_ADDR = 0x38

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






temp1, humi1 = read_aht20()

print(temp1, humi1)
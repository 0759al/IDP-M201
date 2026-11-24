
from machine import ADC, Pin
import time

# Configure ADC
hall_sensor = ADC(Pin(28))


def read_hall_sensor():

    # Read raw ADC value
    raw_value = hall_sensor.read_u16() - 39900
    if raw_value > 1200:
        return 1
    elif raw_value < -1200:
        return -1
    else:
        return 0


while True:

    raw = read_hall_sensor()

    print("ADC Value:", raw)

    print("--------------------------")

    time.sleep(0.5)

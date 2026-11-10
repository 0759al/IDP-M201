from machine import Pin
from time import sleep

# Configure GPIO 18 as an input
sensor = Pin(18, Pin.IN)

while True:
    value = sensor.value()

    print("Pin 18 value:", value)

    sleep(0.5)
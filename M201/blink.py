from machine import Pin
from time import sleep

# Configure GPIO 18 as an input
button = Pin(22, Pin.IN)

while True:
    value = button.value()

    print("Button value:", value)

    sleep(0.5)
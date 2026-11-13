from machine import Pin, Timer
from time import sleep

# Configure GPIO 18 as an input
Orange_LED = Pin(10, Pin.OUT)


def flash():
    if Orange_LED.value() == 1:
        Orange_LED.value(0)
    else:
        Orange_LED.value(1)


Timer.init(mode=Timer.PERIODIC, freq=1, callback=flash())

while True:
    print("x")
    sleep(1)
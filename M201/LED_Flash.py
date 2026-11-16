from machine import Pin, Timer
from time import sleep

# Configure GPIO 10 as an output
Orange_LED = Pin(11, Pin.OUT)



def flash(timer):
    if Orange_LED.value() == 1:
        Orange_LED.value(0)
    else:
        Orange_LED.value(1)

t = Timer(-1)
t.init(mode=Timer.PERIODIC, freq=1, callback=flash)

while True:
    print("x")
    print(Orange_LED.value())
    #flash()
    sleep(1)
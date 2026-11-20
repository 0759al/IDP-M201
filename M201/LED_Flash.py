from machine import Pin, Timer
from time import sleep

# Configure GPIO 10 as an output
Orange_LED = Pin(11, Pin.OUT)

button = Pin(22, Pin.IN) #Might need Pin.PULL_UP or DOWN

def handler(): #https://stackoverflow.com/questions/41272186/python-is-there-a-quick-way-to-break-out-of-all-functions-return-to-main-loop
    print("button")
    

def flash(timer):
    if Orange_LED.value() == 1:
        Orange_LED.value(0)
    else:
        Orange_LED.value(1)

t = Timer(-1)
t.init(mode=Timer.PERIODIC, freq=1, callback=flash)

button.irq(handler=handler, trigger=Pin.IRQ_FALLING)

while True:
    print("x")
    print(Orange_LED.value())
    #flash()
    sleep(1)
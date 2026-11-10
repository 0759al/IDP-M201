from machine import Pin
from time import sleep

# Configure GPIO pins:
IR_1 = Pin(18, Pin.IN) #GPIO Pin: 18, Physical Pin: 24, (Middle Right Sensor)
IR_2 = Pin(19, Pin.IN) #GPIO Pin: 19, Physical Pin: 25, (Middle Left Sensor)
IR_3 = Pin(20, Pin.IN) #GPIO Pin: 20, Physical Pin: 26, (Far Right Sensor)
IR_4 = Pin(21, Pin.IN) #GPIO Pin: 21, Physical Pin: 27, (Far Left Sensor)

while True:
    print("IR_1 Value:", IR_1.value())
    print("IR_2 Value:", IR_2.value())
    print("IR_3 Value:", IR_3.value())
    print("IR_4 Value:", IR_4.value())

    sleep(0.5)
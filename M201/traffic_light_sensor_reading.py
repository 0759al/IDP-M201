from machine import Pin, PWM
from time import sleep


class Motor:
    def __init__(self, dirPin, PWMPin):
        self.mDir = Pin(dirPin, Pin.OUT)
        self.pwm = PWM(Pin(PWMPin))
        self.pwm.freq(1000)
        self.pwm.duty_u16(0)

    def off(self):
        self.pwm.duty_u16(0)

    def Forward(self, speed=100):
        self.mDir.value(0)
        self.pwm.duty_u16(int(65535 * speed / 100))

    def Reverse(self, speed=30):
        self.mDir.value(1)
        self.pwm.duty_u16(int(65535 * speed / 100))

Traffic_Light_Sensor = Pin(9, Pin.IN)
L_Motor = Motor(dirPin=4, PWMPin=5)
R_Motor = Motor(dirPin=7, PWMPin=6)

def forward():
        L_Motor.Forward(80)
        R_Motor.Forward(80)
        moving = True

def read_traffic_light():
        # Placeholder for traffic light detection logic
        # This function should return True if the light is green, False otherwise
        while True:
            reading = Traffic_Light_Sensor.value()
            print("Traffic light sensor value:", reading)
            if reading == 0:
                
                forward()
                break
            sleep(0.5)
        
        
        # return True  # Replace with actual detection logic

read_traffic_light()
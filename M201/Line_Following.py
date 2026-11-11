from machine import Pin, PWM
from utime import sleep

#Motor class from intro code: https://github.com/CambridgeEngineering/PartIB-Integrated-Design-Project/blob/main/sw/test_motor.py
class Motor:
    def __init__(self, dirPin, PWMPin):
        self.mDir = Pin(dirPin, Pin.OUT)  # set motor direction pin
        self.pwm = PWM(Pin(PWMPin))  # set motor pwm pin
        self.pwm.freq(1000)  # set PWM frequency
        self.pwm.duty_u16(0)  # set duty cycle - 0=off
        
    def off(self):
        self.pwm.duty_u16(0)
        
    def Forward(self, speed=100):
        self.mDir.value(0)                     # forward = 0 reverse = 1 motor
        self.pwm.duty_u16(int(65535 * speed / 100))  # speed range 0-100 motor

    def Reverse(self, speed=30):
        self.mDir.value(1)
        self.pwm.duty_u16(int(65535 * speed / 100))



# Configure GPIO pins:
IR_1 = Pin(18, Pin.IN) #GPIO Pin: 18, Physical Pin: 24, (Middle Right Sensor)
IR_2 = Pin(19, Pin.IN) #GPIO Pin: 19, Physical Pin: 25, (Middle Left Sensor)
IR_3 = Pin(20, Pin.IN) #GPIO Pin: 20, Physical Pin: 26, (Far Right Sensor)
IR_4 = Pin(21, Pin.IN) #GPIO Pin: 21, Physical Pin: 27, (Far Left Sensor)

L_Motor = Motor(dirPin=4, PWMPin=5)
R_Motor = Motor(dirPin=7, PWMPin=6)

L_Motor.Forward(100)
R_Motor.Reverse(100)

loops = 5
while loops > 0:
    loops -=1
    print("IR_1 Value:", IR_1.value())
    print("IR_2 Value:", IR_2.value())
    print("IR_3 Value:", IR_3.value())
    print("IR_4 Value:", IR_4.value())

    sleep(0.5)
    
L_Motor.off()
R_Motor.off()
sleep(2)



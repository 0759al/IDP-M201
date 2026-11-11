

from machine import Pin, PWM
from time import sleep


# ----------------------------------
# 1. Motor class
# ----------------------------------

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


# ----------------------------------
# 2. Configure IR sensors
# ----------------------------------

IR_Left = Pin(19, Pin.IN)
IR_Right = Pin(18, Pin.IN)


# ----------------------------------
# 3. Configure motors
# ----------------------------------

L_Motor = Motor(dirPin=4, PWMPin=5)
R_Motor = Motor(dirPin=7, PWMPin=6)


# ----------------------------------
# 4. Moving average function
# ----------------------------------

def moving_average(sensor, readings, window_size=10):

    value = sensor.value()

    readings.append(value)

    if len(readings) > window_size:
        readings.pop(0)

    average = sum(readings) / len(readings)

    return average


# Separate reading histories for each sensor
left_readings = []
right_readings = []


# ----------------------------------
# 5. Motor control functions
# ----------------------------------

def forward():
    L_Motor.Forward(60)
    R_Motor.Forward(60)


def turn_left():
    # L_Motor.off() both should be moving while turning
    L_Motor.Forward(20)
    R_Motor.Forward(60)


def turn_right():
    L_Motor.Forward(60)
    R_Motor.Forward(20)


def stop():
    L_Motor.off()
    R_Motor.off()


# ----------------------------------
# 6. Main line-following loop
# ----------------------------------

try:

    while True:

        # Calculate moving averages
        left_avg = moving_average(
            IR_Left, left_readings, 10
        )

        right_avg = moving_average(
            IR_Right, right_readings, 10
        )

        # White line = sensor value 1
        # Black surface = sensor value 0

        # Threshold for detecting white
        threshold = 0.5

        left_detected = left_avg > threshold
        right_detected = right_avg > threshold

        print("Left average:", left_avg,
              "Right average:", right_avg)

        # Both sensors detect white
        if left_detected and right_detected:
            forward()

        # White line towards left
        elif left_detected and not right_detected:
            turn_left()

        # White line towards right
        elif not left_detected and right_detected:
            turn_right()

        # Neither sensor detects white
        else:
            stop()

        sleep(0.01)


except KeyboardInterrupt:

    stop()
    print("Robot stopped")





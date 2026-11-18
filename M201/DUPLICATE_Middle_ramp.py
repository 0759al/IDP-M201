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
# 2. Main function
# ----------------------------------

def master_line_following():

    IR_Mid_Left = Pin(19, Pin.IN)
    IR_Mid_Right = Pin(18, Pin.IN)
    IR_Front_Right = Pin(20, Pin.IN)
    IR_Front_Left = Pin(21, Pin.IN)
    Traffic_Light_Sensor = Pin(22, Pin.IN)

    L_Motor = Motor(dirPin=4, PWMPin=5)
    R_Motor = Motor(dirPin=7, PWMPin=6)

    # ----------------------------------
    # 3. Sensor moving averages
    # ----------------------------------

    mid_left_readings = []
    mid_right_readings = []
    front_left_readings = []
    front_right_readings = []

    def moving_average(sensor, readings, window_size=5):

        value = sensor.value()
        readings.append(value)

        if len(readings) > window_size:
            readings.pop(0)

        return sum(readings) / len(readings)

    def read_sensors():

        mid_left = moving_average(
            IR_Mid_Left, mid_left_readings, 5)

        mid_right = moving_average(
            IR_Mid_Right, mid_right_readings, 5)

        front_left = moving_average(
            IR_Front_Left, front_left_readings, 5)

        front_right = moving_average(
            IR_Front_Right, front_right_readings, 5)

        return mid_left, mid_right, front_left, front_right

    # ----------------------------------
    # 4. Motor controls
    # ----------------------------------

    def forward():
        L_Motor.Forward(80)
        R_Motor.Forward(80)
        moving = True

    def reverse():
        L_Motor.Reverse(42)
        R_Motor.Reverse(32)
        moving = True

    def turn_left():
        L_Motor.Forward(40)
        R_Motor.Forward(80)
        moving = True

    def reverse_turn_left():
        L_Motor.Reverse(30)
        R_Motor.Reverse(50)
        moving = True

    def reverse_turn_right():
        L_Motor.Reverse(50)
        R_Motor.Reverse(30)
        moving = True

    def turn_right():
        L_Motor.Forward(80)
        R_Motor.Forward(40)
        moving = True

    def stop():
        L_Motor.off()
        R_Motor.off()
        moving = False

    def follow_line(left_avg, right_avg):

        if left_avg > 0.5 and right_avg > 0.5:
            forward()

        elif left_avg > 0.5 and right_avg <= 0.5:
            turn_left()

        elif left_avg <= 0.5 and right_avg > 0.5:
            turn_right()

        else:
            stop()

    def read_traffic_light():
        # Placeholder for traffic light detection logic
        # This function should return True if the light is green, False otherwise
        while True:
            reading = Traffic_Light_Sensor.value()
            sleep(0.5)
            if reading == 0:
                green_light_detected = True
                break

    # ----------------------------------
    # 5. Turning functions
    # ----------------------------------

    def turn_left_90():

        # Stage 1: Hardcoded initial rotation
        L_Motor.Reverse(10)
        R_Motor.Forward(80)

        sleep(3)

    # Mirrored right turn (original left turn)
    def turn_right_90():

        L_Motor.Forward(80)
        R_Motor.Reverse(10)

        sleep(3)

        stop()

    def turn_around():

        L_Motor.Forward(80)
        R_Motor.Reverse(80)

        sleep(2.2)

        stop()
        sleep(0.1)

    # ----------------------------------
    # 6. Original line following
    #    NOW MIRRORED
    # ----------------------------------

    def line_following():

        counter = 0
        switch = True
        green_light_detected = False

        try:
            while True:
                read_traffic_light()  # Check traffic light status
                while not green_light_detected:
                    sleep(0.1)  # Wait until the light turns green
                if green_light_detected == True:
                    break

            while True:
                mid_left, mid_right, front_left, front_right = read_sensors()

                # Detect junction using opposite front sensor
                if front_right > 0.4 and switch:

                    counter += 1
                    switch = False

                    # Junction 5: final right turn and exit
                    if counter == 2:

                        turn_right_90()

                        stop()
                        sleep(1)

                        return

                # Reset junction detection
                if front_right < 0.2:
                    switch = True

                # Normal line following
                follow_line(mid_left, mid_right)

                sleep(0.01)

        except KeyboardInterrupt:
            pass

        finally:
            stop()

    def block_retrieval_on_ramp():
         
        elapsed = 0
        time_dur = 1.4
        
        while elapsed < time_dur:
        
            mid_left, mid_right, front_left, front_right = read_sensors()
        
            follow_line(mid_left, mid_right)
        
            sleep(0.01)
            elapsed += 0.01
        
        stop()
        sleep(1)
        
        turn_around()
        
        stop()
        sleep(0.5)

    def read_traffic_light():
        # Placeholder for traffic light detection logic
        # This function should return True if the light is green, False otherwise
        print("Reading traffic light sensor...")
        print("Traffic light sensor value:", Traffic_Light_Sensor.value())
        # return True  # Replace with actual detection logic

    line_following()
    block_retrieval_on_ramp()


master_line_following()

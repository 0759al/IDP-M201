# from machine import Pin, PWM
# from utime import sleep

# #Motor class from intro code: https://github.com/CambridgeEngineering/PartIB-Integrated-Design-Project/blob/main/sw/test_motor.py
# class Motor:
#     def __init__(self, dirPin, PWMPin):
#         self.mDir = Pin(dirPin, Pin.OUT)  # set motor direction pin
#         self.pwm = PWM(Pin(PWMPin))  # set motor pwm pin
#         self.pwm.freq(1000)  # set PWM frequency
#         self.pwm.duty_u16(0)  # set duty cycle - 0=off
        
#     def off(self):
#         self.pwm.duty_u16(0)
        
#     def Forward(self, speed=100):
#         self.mDir.value(0)                     # forward = 0 reverse = 1 motor
#         self.pwm.duty_u16(int(65535 * speed / 100))  # speed range 0-100 motor

#     def Reverse(self, speed=30):
#         self.mDir.value(1)
#         self.pwm.duty_u16(int(65535 * speed / 100))



# # Configure GPIO pins:
# IR_1 = Pin(18, Pin.IN) #GPIO Pin: 18, Physical Pin: 24, (Middle Right Sensor)
# IR_2 = Pin(19, Pin.IN) #GPIO Pin: 19, Physical Pin: 25, (Middle Left Sensor)
# IR_3 = Pin(20, Pin.IN) #GPIO Pin: 20, Physical Pin: 26, (Far Right Sensor)
# IR_4 = Pin(21, Pin.IN) #GPIO Pin: 21, Physical Pin: 27, (Far Left Sensor)

# L_Motor = Motor(dirPin=4, PWMPin=5)
# R_Motor = Motor(dirPin=7, PWMPin=6)

# L_Motor.Forward(100)
# R_Motor.Reverse(100)

# loops = 5
# while loops > 0:
#     loops -=1
#     print("IR_1 Value:", IR_1.value())
#     print("IR_2 Value:", IR_2.value())
#     print("IR_3 Value:", IR_3.value())
#     print("IR_4 Value:", IR_4.value())

#     sleep(0.5)
    
# L_Motor.off()
# R_Motor.off()
# sleep(2)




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

def master_line_following():
    IR_Mid_Left = Pin(19, Pin.IN)
    IR_Mid_Right = Pin(18, Pin.IN)

    IR_Front_Right = Pin(20, Pin.IN)
    IR_Front_Left = Pin(21, Pin.IN)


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

        return sum(readings) / len(readings)


    # Separate reading histories

    mid_left_readings = []
    mid_right_readings = []
    front_left_readings = []
    front_right_readings = []


    # ----------------------------------
    # 5. Read all sensors
    # ----------------------------------

    def read_sensors():

        mid_left = moving_average(
            IR_Mid_Left, mid_left_readings,5
        )

        mid_right = moving_average(
            IR_Mid_Right, mid_right_readings, 5
        )

        front_left = moving_average(
            IR_Front_Left, front_left_readings, 5
        )

        front_right = moving_average(
            IR_Front_Right, front_right_readings, 5
        )

        return mid_left, mid_right, front_left, front_right


    # ----------------------------------
    # 6. Motor control functions
    # ----------------------------------

    def forward():
        L_Motor.Forward(60)
        R_Motor.Forward(60)


    def turn_left():
        L_Motor.Forward(20)
        R_Motor.Forward(60)


    def turn_right():
        L_Motor.Forward(60)
        R_Motor.Forward(20)


    def stop():
        L_Motor.off()
        R_Motor.off()


    # ----------------------------------
    # 7. Normal line following
    # ----------------------------------

    def follow_line(left_avg, right_avg):

        threshold = 0.5

        left_detected = left_avg > threshold
        right_detected = right_avg > threshold

        if left_detected and right_detected:
            forward()

        elif left_detected and not right_detected:
            turn_left()

        elif not left_detected and right_detected:
            turn_right()

        else:
            stop()


    # ----------------------------------
    # 8. Hard-coded 90 degree left turn
    # ----------------------------------

    def turn_left_90():

        print("Performing 90 degree left turn")

        # Rotate left
        # L_Motor.Reverse(50)
        L_Motor.Reverse(5)
        R_Motor.Forward(50)

        sleep(3)  # CALIBRATE for approximately 90 degrees

        stop()
        sleep(0.1)

        # Move forward to clear original junction
        forward()
        sleep(0.1)

        stop()
        sleep(0.1)

        print("Turn completed")

    def turn_right_90():

        print("Performing 90 degree right turn")

        # Rotate right
        L_Motor.Forward(50)
        R_Motor.Reverse(5)

        sleep(3)  # CALIBRATE for approximately 90 degrees

        stop()
        sleep(0.1)

        # Move forward to clear original junction
        forward()
        sleep(0.1)

        stop()
        sleep(0.1)

        print("Turn completed")

    def turn_around():
        
        print("Performing 180 degree turn")

        # Rotate right for 180 degrees
        L_Motor.Forward(30)
        R_Motor.Reverse(30)

        sleep(5.6)  # CALIBRATE for approximately 180 degrees

        stop()
        sleep(0.1)

        # Move forward to clear original junction
        forward()
        sleep(0.1)

        stop()
        sleep(0.1)

        print("Turn completed")

    # ----------------------------------
    # 9. Main line-following loop
    # ----------------------------------

    def line_following():

        counter = 0
        switch = True

        # Turn at junctions 1 and 4
        turn_at_counts = {1, 4}

        print("Starting line following")

        try:

            while True:

                # Read sensor averages

                mid_left, mid_right, front_left, front_right = read_sensors()

                # ----------------------------------
                # Junction detection
                # ----------------------------------

                if front_left > 0.4 and switch:

                    counter += 1
                    switch = False

                    print("Junction detected!")
                    print("Junction counter:", counter)

                    # ----------------------------------
                    # Turn at junction 1 or 4
                    # ----------------------------------

                    if counter == 1 or counter == 4:

                        turn_left_90()

                        # Stop completely after junction 4
                        if counter == 4:
                            stop()
                            sleep(0.2)
                            turn_left_90()
                            turn_right_90()
                            turn_around()
                            
                            print("Junction 4 reached.")
                            print("Robot has stopped.")
                            break

                        # Resume normal line following
                        continue

                # Reset junction detection
                # after leaving white marking

                if front_left < 0.2:
                    switch = True

                # ----------------------------------
                # Normal line following
                # ----------------------------------

                follow_line(mid_left, mid_right)

                print(
                    "Mid Left:", mid_left,
                    "Mid Right:", mid_right,
                    "Front Left:", front_left,
                    "Junctions:", counter
                )

                sleep(0.01)

        except KeyboardInterrupt:

            print("Robot interrupted")

        finally:

            stop()
            print("Motors stopped")
            print("Total junctions detected:", counter)


    # ----------------------------------
    # 10. Start robot
    # ----------------------------------
    line_following()
    






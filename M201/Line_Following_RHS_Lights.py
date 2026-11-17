
from machine import Pin, PWM, Timer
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

    L_Motor = Motor(dirPin=4, PWMPin=5)
    R_Motor = Motor(dirPin=7, PWMPin=6)

    Orange_LED = Pin(11, Pin.OUT)
    moving = False
    

    # ----------------------------------
    # 3. Sensor moving averages
    # ----------------------------------

    mid_left_readings = []
    mid_right_readings = []
    front_left_readings = []
    front_right_readings = []

    def flash(timer):
        if (moving == False):
            Orange_LED.value(0)
        else:
            if (Orange_LED.value() == 1):
                Orange_LED.value(0)
            else:
                Orange_LED.value(1)

    t = Timer(-1)
    t.init(mode=Timer.PERIODIC, freq=1, callback=flash) #initialize timer for orange LED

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

    def reverse_follow_line(left_avg, right_avg):

        if left_avg > 0.5 and right_avg > 0.5:
            reverse()

        elif left_avg > 0.5 and right_avg <= 0.5:
            stop()
            sleep(0.1)
            reverse_turn_right()
            sleep(0.2)

        elif left_avg <= 0.5 and right_avg > 0.5:
            stop()
            sleep(0.1)
            reverse_turn_left()
            sleep(0.2)
        else:
            stop()

    # ----------------------------------
    # 5. Turning functions
    # ----------------------------------

    # def turn_left_90():

    #     L_Motor.Reverse(5)
    #     R_Motor.Forward(50)

    #     sleep(2.5)
    #     #typically would turn for 0.5 seconds more
    #     while True:
    #         mid_left, mid_right, front_left, front_right = read_sensors()
    #         sleep(0.01)
    #         if left_avg<0.7 and right_avg <0.7:
    #             break
    #     stop()
    #     sleep(0.1)

    #     forward()
    #     sleep(0.1)

    #     stop()
    #     sleep(0.1)
    def turn_left_90():

        # Stage 1: Hardcoded initial rotation
        L_Motor.Reverse(10)
        R_Motor.Forward(80)

        sleep(3)

    
 
        # Stage 2: Continue turning until both middle
        # sensors detect light (> 0.7)

        # while True:

        #     mid_left, mid_right, front_left, front_right = read_sensors()

        #     if mid_left > 0.7 and mid_right > 0.7:
        #         stop()
        #         return

        #     sleep(0.1)

        # Stage 3: Stop turning
        
        

    def turn_right_90():

        L_Motor.Forward(80)
        R_Motor.Reverse(10)

        sleep(3)

    def turn_around():

        L_Motor.Forward(70)
        R_Motor.Reverse(70)

        sleep(3)

    # ----------------------------------
    # 6. Original line following
    # ----------------------------------

    def line_following():

        counter = 0
        switch = True

        try:
            while True:

                mid_left, mid_right, front_left, front_right = read_sensors()

                # Detect junction
                if front_left > 0.4 and switch:

                    counter += 1
                    switch = False

                    # Junction 5: final turn and exit
                    if counter == 5:

                        turn_left_90()

                        stop()
                        

                        return

                    # Junction 2: turn left
                    elif counter == 2:

                        turn_left_90()
            
                        continue

                # Reset junction detection
                if front_left < 0.2:
                    switch = True

                # Normal line following
                follow_line(mid_left, mid_right)

                sleep(0.01)

        except KeyboardInterrupt:
            pass

        finally:
            stop()

    # ----------------------------------
    # 7. Block retrieval
    # ----------------------------------

    def block_retrieval():

        front_left_readings[:] = []
        front_right_readings[:] = []
        mid_left_readings[:] = []
        mid_right_readings[:] = []

        # Continuously follow the line for 1.4 seconds
        elapsed = 0
        time_dur = 1.7
        while elapsed < time_dur:

            mid_left, mid_right, front_left, front_right = read_sensors()

            follow_line(mid_left, mid_right)

            sleep(0.01)
            elapsed += 0.01

        # Stop before turning around
        stop()
        sleep(1)

        # Perform 180 degree turn
        #turn_around()

        #stop()
        #sleep(0.5)
        while True:

            mid_left, mid_right, front_left, front_right = read_sensors()

            if front_left > 0.4 and front_right > 0.4:

                stop()
                sleep(1)
                break
            reverse_follow_line(mid_left, mid_right)
            sleep(0.05)
        turn_left_90()
        

        

    # ----------------------------------
    # 8. Mirrored line following
    # ----------------------------------

    def mirrored_line_following():

        counter = 0
        switch = True

        turn_at_counts = {1, 3, 5}

        try:

            while True:

                mid_left, mid_right, front_left, front_right = read_sensors()

                # Junction detection

                if front_right > 0.5 and switch:

                    counter += 1
                    switch = False

                    # Required right turns
                    if counter == 5:
                            # Final junction
                            stop()
                            sleep(100)
                            break

                    if counter in turn_at_counts:

                        turn_right_90()


                        # Special block retrieval at junction 1

                        if counter == 1:
                            

                            # Drive forward until marking detected

                            front_left_readings[:] = []
                            front_right_readings[:] = []

                            while True:

                                mid_left, mid_right, front_left, front_right = read_sensors()

                                follow_line(mid_left, mid_right)

                                if front_left > 0.4 and front_right > 0.4:

                                    stop()
                                    break

                                sleep(0.01)

                            # Wait 2 seconds

                            sleep(2)

                            # Reverse

                            front_left_readings[:] = []
                            front_right_readings[:] = []

                            reverse()
                            sleep(1)

                            while True:

                                mid_left, mid_right, front_left, front_right = read_sensors()

                                if front_left > 0.4 and front_right > 0.4:

                                    stop()
                                    break

                                sleep(0.01)

                            # Turn left

                            sleep(1)

                            turn_left_90()

                            # Clear old marking

                            front_right_readings[:] = []

                            while True:

                                mid_left, mid_right, front_left, front_right = read_sensors()

                                if front_right < 0.2:
                                    break

                                forward()
                                sleep(0.01)

                            stop()

                            switch = True

                            sleep(0.1)

                        continue

                # Normal junction reset

                if front_right < 0.2:
                    switch = True

                # Normal line following

                follow_line(mid_left, mid_right)

                sleep(0.01)

        except KeyboardInterrupt:
            pass

        finally:

            stop()

    # ----------------------------------
    # 9. Start sequence
    # ----------------------------------

    #line_following()
    #stop()
    #block_retrieval()
    #mirrored_line_following()
    while True:
        mid_left, mid_right, front_left, front_right = read_sensors()
        sleep(0.1)
        reverse_follow_line(mid_left, mid_right)
        if mid_left > 0.5 and mid_right > 0.5:
            stop()
            break()
   
    


# ----------------------------------
# 10. Run program
# ----------------------------------

master_line_following()

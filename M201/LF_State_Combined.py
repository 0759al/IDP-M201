from machine import Pin, PWM, Timer, ADC
from time import sleep

#Stop class for button
class StopRequested(Exception):
    pass

#Motor class - initialise PWM, define fundamental functions (forward, reverse, off)
class Motor:
    def __init__(self, dirPin, PWMPin, stop_check=None):
        self.mDir = Pin(dirPin, Pin.OUT)
        self.pwm = PWM(Pin(PWMPin))
        self.pwm.freq(1000)
        self.pwm.duty_u16(0)
        self.stop_check = stop_check

    def off(self):
        self.pwm.duty_u16(0)

    def Forward(self, speed=100):
        if self.stop_check is not None:
            self.stop_check()
        self.mDir.value(0)
        self.pwm.duty_u16(int(65535 * speed / 100))

    def Reverse(self, speed=30):
        if self.stop_check is not None:
            self.stop_check()
        self.mDir.value(1)
        self.pwm.duty_u16(int(65535 * speed / 100))

#Servo class, initialise PWM, basic function to convert required angle to duty value to pass to servo
class Servo:
    MIN_DUTY = 1638  # 0°
    MID_DUTY = 4915  # 135°
    MAX_DUTY = 8192  # 270°

    def __init__(self, ServoPin, stop_check=None):
        self.servo = PWM(ServoPin)
        self.servo.freq(50)
        self.stop_check = stop_check

    def set_angle(self, angle):
        if self.stop_check is not None:
            self.stop_check()
        if angle < 0:
            angle = 0
        if angle > 270:
            angle = 270
        duty = int(Servo.MIN_DUTY + (angle / 270) * (Servo.MAX_DUTY - Servo.MIN_DUTY))
        self.servo.duty_u16(duty)

#Main class called by board
class LF:
    def __init__(self):
        #initialise navigation variables (region numbers based on our coordinate system, drop-off points, booleans etc.)
        self.line_count = 0
        self.box_polarity = 0
        self.current_region = 0
        self.available_regions = [1, 2, 0]
        self.available_drop_points = [[], [1, 2], [1, 2], [], []]
        self.current_stage = 0
        self.prev_stage = 0
        self.prev_region = 0
        self.first = False
        #servo duty constants
        self.MIN_DUTY = 1638
        self.MID_DUTY = 4915
        self.MAX_DUTY = 8192
        # LED and stop-button state.
        self.operational = False
        self.stop_requested = False
        #initialise sensors, motors, LEDs with GPIO pins on board
        self.IR_Mid_Left = Pin(19, Pin.IN)
        self.IR_Mid_Right = Pin(18, Pin.IN)
        self.IR_Front_Right = Pin(20, Pin.IN)
        self.IR_Front_Left = Pin(21, Pin.IN)
        self.Traffic_Light_Sensor = Pin(9, Pin.IN)
        self.servo_grabber = Servo(Pin(15), stop_check=self.check_stop)
        self.servo_lifter = Servo(Pin(13), stop_check=self.check_stop)
        self.hall_sensor = ADC(Pin(28))
        self.Orange_LED = Pin(11, Pin.OUT)
        self.Red_LED = Pin(10, Pin.OUT)
        self.Green_LED = Pin(12, Pin.OUT)
        self.Orange_LED.value(0)
        self.moving = True
        self.L_Motor = Motor(dirPin=4, PWMPin=5, stop_check=self.check_stop)
        self.R_Motor = Motor(dirPin=7, PWMPin=6, stop_check=self.check_stop)
        #arrays for reading line-following sensors to calculate moving average
        self.mid_left_readings = []
        self.mid_right_readings = []
        self.front_left_readings = []
        self.front_right_readings = []
        # Register the interrupt after the motors and LED exist.
        self.stop_button = Pin(22, Pin.IN)
        self.stop_button.irq(handler=self.button_handler, trigger=Pin.IRQ_FALLING)
        self.t = Timer(-1)
        self.t.init(mode=Timer.PERIODIC, period=500, callback=self.LED_flash)

    def button_handler(self, pin):
        # Latch the stop request without sleeping or looping
        # inside the interrupt.
        self.stop_requested = True
        self.operational = False
        self.moving = False
        self.Orange_LED.value(0)
        self.L_Motor.off()
        self.R_Motor.off()

    def check_stop(self):
        if self.stop_requested:
            raise StopRequested("Stop button pressed")
    

    #flash yellow LED when bot is operational
    def LED_flash(self, timer):
        if self.operational and not self.stop_requested:
            self.Orange_LED.toggle()
        else:
            self.Orange_LED.value(0)

    #testing util to test whether bot can navigate to required coordinates
    def navigation_test(self):
        self.check_stop()
        self.operational = True
        try:
            self.navigation(3, 3)
            sleep(1)
            self.turn_right_180_LF()
            self.navigation(1, 3)
            sleep(1)
            self.turn_right_180_LF()
            sleep(1)
            self.navigation(2, 1)
            sleep(1)
        except StopRequested:
            print("Navigation test stopped.")
        finally:
            self.operational = False
            self.stop()
            self.Orange_LED.value(0)

    """
    Movement Functions
    """
    #tight turn at bays
    def tight_left_LF(self):
        self.reset_running_average()
        self.R_Motor.Forward(65)
        self.L_Motor.Reverse(5)
        time = 0
        turning = True
        for x in range(500):
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            time += 0.01
            if (mid_left < 0.4) and (time > 1):
                self.L_Motor.Forward(30)
                turning = False
            if turning == False and mid_left > 0.6:
                self.follow_line(mid_left, mid_right)
            sleep(0.01)

    def forward(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(80)

    def reverse(self):
        self.L_Motor.Reverse(42)
        self.R_Motor.Reverse(36)

    def turn_left(self):
        self.L_Motor.Forward(30)
        self.R_Motor.Forward(80)

    def turn_right(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(30)

    def stop(self):
        self.moving = False
        self.L_Motor.off()
        self.R_Motor.off()

    #at turning junctions
    def turn_right_90(self):
        self.forward()
        sleep(0.15)
        self.stop()
        self.L_Motor.Forward(93)
        self.R_Motor.Forward(0)
        sleep(1.4)
        self.stop()

    #turning functions with line following (stops when it detects the line automatically)
    def turn_left_90(self):
        self.forward()
        sleep(0.15)
        self.stop()
        self.L_Motor.Forward(0)
        self.R_Motor.Forward(93)
        sleep(1.6)
        self.stop()

    def turn_right_90_LF(self):
        self.L_Motor.Forward(85)
        self.R_Motor.Forward(20)
        sleep(2.0)
        self.reset_running_average()
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if mid_right > 0 and mid_left > 0:
                sleep(0.05)
                self.stop()
                return

    def turn_left_90_LF(self):
        self.R_Motor.Forward(85)
        self.L_Motor.Forward(20)
        sleep(2.1)
        self.reset_running_average()
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if mid_left > 0 and mid_right > 0:
                sleep(0.05)
                self.stop()
                return

    def turn_right_180_LF(self):
        self.L_Motor.Forward(62)
        self.R_Motor.Reverse(62)
        sleep(2.3)
        self.reset_running_average()
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if mid_right > 0.4:
                sleep(0.05)
                self.stop()
                return

    def turn_left_180_LF(self):
        self.R_Motor.Forward(62)
        self.L_Motor.Reverse(62)
        sleep(2.3)
        self.reset_running_average()
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if mid_left > 0:
                sleep(0.05)
                self.stop()
                return

    #testing util to test sequences of turns for debugging, setting constant values
    def turn_test(self):
        self.check_stop()
        self.operational = True
        try:
            self.point_turn_left_at_center()
            sleep(2)
            self.point_turn_right_at_center()
            sleep(2)
            self.turn_left_90()
            sleep(2)
            self.turn_right_90()
            sleep(2)
            self.turn_left_180()
            sleep(2)
        except StopRequested:
            print("Turn test stopped.")
        finally:
            self.operational = False
            self.stop()
            self.Orange_LED.value(0)

    #set grabber servo to close to grab the box
    def grab_box(self):
        self.servo_grabber.set_angle(115)
        sleep(0.5)
        self.servo_grabber.set_angle(100)
        sleep(0.5)
        self.servo_grabber.set_angle(68)

    #set grabber servo to open to release the box
    def release_box(self):
        self.servo_lifter.set_angle(60)
        sleep(0.5)
        self.servo_lifter.set_angle(55)
        sleep(0.5)
        self.servo_lifter.set_angle(50)
        self.servo_grabber.set_angle(68)
        sleep(0.5)
        self.servo_grabber.set_angle(100)
        sleep(0.5)
        self.servo_grabber.set_angle(115)
        sleep(1)
        self.servo_lifter.set_angle(60)

    #point turns
    def point_turn_left_at_center(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(80)
        sleep(0.5)
        self.L_Motor.Reverse(60)
        self.R_Motor.Forward(60)
        sleep(1.7)
        self.L_Motor.Reverse(60)
        self.R_Motor.Reverse(60)
        sleep(0.7)
        self.stop()

    def point_turn_right_at_center(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(80)
        sleep(0.6)
        self.L_Motor.Forward(60)
        self.R_Motor.Reverse(60)
        sleep(1.2)
        self.L_Motor.Reverse(60)
        self.R_Motor.Reverse(60)
        sleep(1)
        self.stop()

    def fast_reverse(self):
        self.L_Motor.Reverse(72)
        self.R_Motor.Reverse(66)

    def slow_forward(self):
        self.L_Motor.Forward(40)
        self.R_Motor.Forward(40)

    def turn_left_180(self):
        self.L_Motor.Reverse(62)
        self.R_Motor.Forward(62)
        sleep(2.65)
        self.stop()

    def turn_right_180(self):
        self.R_Motor.Reverse(62)
        self.L_Motor.Forward(62)
        sleep(2.7)
        self.stop()

    #line-following
    def reverse_line_follow(self, mid_left, mid_right):
        if mid_left < 0.5 and mid_right > 0.5:
            self.L_Motor.Reverse(26)
            self.R_Motor.Reverse(32)
        elif mid_right < 0.5 and mid_left > 0.5:
            self.R_Motor.Reverse(22)
            self.L_Motor.Reverse(36)
        sleep(0.01)
        self.reverse()

    def follow_line(self, left_avg, right_avg):
        if left_avg > 0.5 and right_avg > 0.5:
            self.forward()
        elif left_avg > 0.5 and right_avg <= 0.5:
            self.turn_left()
        elif left_avg <= 0.5 and right_avg > 0.5:
            self.turn_right()
        else:
            self.stop()    

    #calculate moving average of 5 values
    def moving_average(self, sensor, readings, window_size=5):
        self.check_stop()
        value = sensor.value()
        readings.append(value)
        if len(readings) > window_size:
            readings.pop(0)
        return sum(readings) / len(readings)

    #read sensors
    def read_sensors(self):
        self.check_stop()
        mid_left = self.moving_average(self.IR_Mid_Left, self.mid_left_readings, 5)
        mid_right = self.moving_average(self.IR_Mid_Right, self.mid_right_readings, 5)
        front_left = self.moving_average(
            self.IR_Front_Left, self.front_left_readings, 5
        )
        front_right = self.moving_average(
            self.IR_Front_Right, self.front_right_readings, 5
        )
        return mid_left, mid_right, front_left, front_right


    def lifting_reset(self):
        self.servo_lifter.set_angle(60)

    

    """
    start() - Main loop called
    """

    def start(self):
        self.check_stop()
        #bot is moving, set booleans to True to flash yellow LED
        self.operational = True
        self.moving = True
        #try-except block to turn off yellow LED if bot is not operational
        try:
            #loops until there are no more available regions to navigate to
            while len(self.available_regions) > 0:
                dest = self.available_regions.pop(0) #gets next destination
                self.navigation(dest, 3) #navigates to destination
                self.master_check_bays() #calls bay check function to navigate around inside bays, turn, check polarity of boxes in bays
                if self.box_polarity == -1: #South
                    self.navigation(2, self.select_drop_point(2)) #drops off on RHS
                    self.drop_box_new()
                elif self.box_polarity == 1: #North
                    self.navigation(1, self.select_drop_point(1)) #drops off on LHS
                    self.drop_box_new()
            self.moving = False
            self.stop()
            # Keep the LED flashing during the return journey.
            self.navigation(0, 0)
            self.stop()
        except StopRequested:
            print("Mission stopped by stop button.")
        finally:
            self.operational = False
            self.stop()
            self.Orange_LED.value(0)

    #test util for traffic light readings
    def traffic_light(self):
        light = False
        readings = [1, 1, 1, 1, 1]
        while True:
            reading = self.moving_average(self.Traffic_Light_Sensor, readings, 5)
            if reading < 0.1:
                light = True
                break
            sleep(0.5)

    # Select the next available drop-off stage for a region.
    # When only one stage remains, it is chosen and removed.
    # With two stages, choose the higher stage if already in the region,
    # otherwise choose the lower stage, then remove the selected stage.
    # Return 0 if there are no available drop-off stages.
    def select_drop_point(self, region):
        drop_points = self.available_drop_points[region]
        if len(drop_points) == 1:
            stage = drop_points[0]
            self.available_drop_points[region] = []
            return stage
        elif len(drop_points) == 2:
            if self.current_region == region:
                stage = max(drop_points)
            else:
                stage = min(drop_points)
            self.available_drop_points[region].remove(stage)
            return stage
        else:
            return 0

    #reset the running averages at tight turns for example
    def reset_running_average(self):
        self.mid_left_readings = []
        self.mid_right_readings = []
        self.front_left_readings = []
        self.front_right_readings = []


    #point turn, move forward until boundary of drop-off box is detected, reverse slightly, drop it off,
    #release the box, set LEDs to 0, reverse again until bot hits the main line
    def drop_box_new(self):
        print(self.current_region, self.prev_stage)
        if self.current_region == 2:
            if self.prev_stage == 3:
                self.point_turn_right_at_center()
            else:
                self.point_turn_left_at_center()
                self.L_Motor.Reverse(43)
                self.R_Motor.Forward(43)
                sleep(0.2)
        else:
            if self.prev_stage == 3:
                self.point_turn_left_at_center()
                self.L_Motor.Reverse(43)
                self.R_Motor.Forward(43)
                sleep(0.2)
            else:
                self.point_turn_right_at_center()
        sleep(0.5)
        self.front_left_readings = []
        self.front_right_readings = []
        self.forward()
        sleep(0.3)
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            if (front_left > 0.5) or (front_right > 0.5):
                self.stop()
                break
            sleep(0.01)
        self.stop()
        self.fast_reverse()
        sleep(0.3)
        self.stop()
        self.release_box()
        sleep(0.5)
        self.Red_LED.value(0)
        self.Green_LED.value(0)
        elapsed = 0
        self.reset_running_average()
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.fast_reverse()
            elapsed += 0.01
            sleep(0.01)
            if (front_left > 0.5 or front_right > 0.5) and elapsed > 0.5:
                sleep(0.1)
                self.stop()
                print("stopped")
                return


    #main navigation function, 
    def navigation(self, desired_region, desired_stage):
        self.check_stop()
        self.reset_running_average()

        #The start is the only place where either stage or region is zero, therefore both must be zero to find a valid state
        if (desired_stage == self.current_stage) and (
            desired_region == self.current_region
        ):
            return
        if (desired_region == 0) or (desired_stage == 0):
            desired_region = 0
            desired_stage = 0
        elif (desired_region != self.current_region) and (self.current_region != 0):
            self.navigation(0, 0) #return to the start, before then line following out again
            self.prev_stage = 0
        print(
            f"Current Region: {self.current_region}, "
            f"Desired Region: {desired_region}"
        )
        print(
            f"Current Stage: {self.current_stage}, " f"Desired Stage: {desired_stage}"
        )
        print(
            f"Previous Region: {self.prev_region}, "
            f"Previous Stage: {self.prev_stage}"
        )


        #Find number of junctions to stop at
        if (desired_region > 2): stop_count = 2 #+1 for boundary of the start square, then the stopping line
        else:
            stop_count = abs(self.current_stage - desired_stage)
            if (desired_region == 0) or (self.current_region == 0): stop_count += 2 # +1 for bottom corner, +1 for boundary of start box
        print(f'stop count: {stop_count}')


        #Turn the required direction
        if (self.current_stage == 0): #At centre, turn required direction
            if (self.prev_region == 0): #Starting at centre
                if desired_region == 1:
                    self.point_turn_left_at_center()
                    turn_sensor = 3
                elif desired_region == 2:
                    self.point_turn_right_at_center()
                    turn_sensor = 2
            elif self.prev_region == 1:
                turn_sensor = 2
                if desired_region > 2:
                    self.point_turn_left_at_center()
                elif desired_region == 2:
                    self.forward()
                    sleep(0.5)
            elif self.prev_region == 2:
                turn_sensor = 3
                if desired_region > 2:
                    self.point_turn_right_at_center()
                elif desired_region == 1:
                    self.forward()
                    sleep(0.5)
            elif self.prev_region > 2:
                if desired_region == 1:
                    self.point_turn_right_at_center()
                    turn_sensor = 3
                elif desired_region == 2:
                    self.point_turn_left_at_center()
                    turn_sensor = 2
        #Moving towards the centre, on the lower level
        elif self.current_region < 3:
            if self.current_stage > desired_stage:
                if self.current_region == 1:
                    if self.current_stage != 3:
                        self.turn_right_90()
                    turn_sensor = 2
                elif self.current_region == 2:
                    if self.current_stage != 3:
                        self.turn_left_90()
                    turn_sensor = 3
            elif self.current_stage < desired_stage:
                if self.current_region == 1:
                    self.turn_left_90()
                    turn_sensor = 3
                elif self.current_region == 2:
                    self.turn_right_90()
                    turn_sensor = 2
        if desired_region == 3:
            turn_sensor = 2
        elif desired_region == 4:
            turn_sensor = 3

        count = 0 #Junction counter
        turn = True #Track if turned recently

        self.reset_running_average()
        while True:
            line_sensors = self.read_sensors()
            if (line_sensors[turn_sensor] > 0.4) and (turn):
                count += 1
                turn = False
                print(f"count: {count}")
                if count == stop_count:
                    self.stop()
                    self.prev_region = self.current_region
                    self.prev_stage = self.current_stage
                    self.current_stage = desired_stage
                    self.current_region = desired_region
                    return
                elif (
                    (stop_count - count == 2)
                    and (desired_stage == 0)
                    and (self.current_region < 3)
                ):
                    if self.current_region == 1:
                        self.turn_left_90()
                    elif self.current_region == 2:
                        self.turn_right_90()
                    continue
                elif (self.current_stage == 0) and (count == 2):
                    if desired_region == 1:
                        self.turn_right_90()
                    elif desired_region == 2:
                        self.turn_left_90()
                    continue
            if line_sensors[turn_sensor] < 0.2:
                turn = True
            self.follow_line(line_sensors[0], line_sensors[1])
            sleep(0.01)

    
    #turn right and then line-follow for time_dur till end of bay
    def aligning(self):
        if self.current_region == 1 or self.current_region == 4:
            self.point_turn_right_at_center()
            time_dur = 2.87
        if self.current_region == 2 or self.current_region == 3:
            self.point_turn_left_at_center()
            if self.first:
                time_dur = 2.72
            else:
                time_dur = 2.8
        self.first = False
        elapsed = 0
        while elapsed < time_dur:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            sleep(0.01)
            elapsed += 0.01
            if mid_left < 0.5 and mid_right < 0.5:
                self.stop()
                sleep(0.5)
                return
        self.stop()
        sleep(0.5)

    #after checking bay (and grabbing a box if it is there), reverse, turn around, line follow until bot hits main line
    def back_on_track(self):
        self.fast_reverse()
        sleep(1.3)
        if self.current_region == 1 or self.current_region == 4:
            self.turn_right_180_LF()
        if self.current_region == 2 or self.current_region == 3:
            self.turn_left_180_LF()
        sleep(0.5)
        mid_left, mid_right, front_left, front_right = self.read_sensors()
        while front_right < 0.5 and front_left < 0.5:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            sleep(0.01)
        self.stop()
        sleep(0.5)

    def next_junction(self):
        #this function assumes you are stopped (after detecting a junction) at the end of the route, then turn left/right,
        #line-follow until next junction, then stop and turn left/right

        if self.current_region == 1 or self.current_region == 4:
            self.turn_right_90()
            self.fast_reverse()
            sleep(1)
            self.stop()
            right_dir = True
        if self.current_region == 2 or self.current_region == 3:
            self.turn_left_90()
            self.fast_reverse()
            sleep(1)
            self.stop()
            right_dir = False
        elapsed = 0
        time_dur = 2
        while elapsed < time_dur:
            front_left_readings = []
            front_right_readings = []
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            sleep(0.01)
            elapsed += 0.01
            if front_left > 0.5 or front_right > 0.5:
                sleep(0.38)
                break
        self.stop()
        sleep(0.5)

    #read hall sensor values, set box_polarity variable accordingly
    def hall_sensor_check(self):
        self.check_stop()
        raw_value = self.hall_sensor.read_u16() - 39900
        if raw_value > 1200:
            self.box_polarity = 1
            self.Red_LED.value(1)
            self.Green_LED.value(0)
        elif raw_value < -1200:
            self.box_polarity = -1
            self.Red_LED.value(0)
            self.Green_LED.value(1)
        else:
            self.box_polarity = 0
            self.Red_LED.value(0)
            self.Green_LED.value(0)

    #master function of navigating around, checking bays
    def master_check_bays(self):
        junction_count = 0
        self.box_polarity = 0
        switch = True
        #check all 6 junctions but break out of the loop if a box is detected
        while junction_count < 6:
            self.check_stop()
            if junction_count == 1:
                self.first = True
            if self.box_polarity == 0:
                self.aligning()
                junction_count += 1
                sleep(0.5)
                self.hall_sensor_check()
            if self.box_polarity != 0:
                self.grab_box()
            else:
                pass
            self.back_on_track()
            if self.box_polarity == 0 and junction_count != 6:
                self.next_junction()
            elif self.box_polarity != 0:
                break
        #after grabbing a box, check which region the bot is in and turn accordingly
        if self.current_region == 1 or self.current_region == 4:
            self.turn_left_90()
            self.fast_reverse()
            sleep(0.9)
            self.stop()
        if self.current_region == 2 or self.current_region == 3:
            self.turn_right_90()
            self.fast_reverse()
            sleep(0.9)
            self.stop()
        
        #skip ann appropriate number of junctions and keep decrementing turn_at_count to get back to the main line 
        turn_at_count = junction_count
        self.stop()
        sleep(1)
        while turn_at_count > 0:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            sleep(0.01)
            if switch and (front_left > 0.5 or front_right > 0.5):
                turn_at_count -= 1
                switch = False
            if front_left < 0.2 and front_right < 0.2:
                switch = True
        if turn_at_count == 0:
            self.forward()
            sleep(0.25)
            self.stop()
            sleep(0.5)
        pass

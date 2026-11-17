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


class LF:
    def __init__(self):
        self.line_count = 0 #how many white lines have been passed
        self.box_polarity = 0 #0 = no box/neutral, 1 = north/left, -1 = south/right
        self.current_region = 0 # 0 = start, 1 = LHS, 2 = RHS, 3 = Top LHS, 4 = Top RHS
        self.available_regions = [1, 2, 3, 4]
        self.current_stage = 0

        self.IR_Mid_Left = Pin(19, Pin.IN)
        self.IR_Mid_Right = Pin(18, Pin.IN)
        self.IR_Front_Right = Pin(20, Pin.IN)
        self.IR_Front_Left = Pin(21, Pin.IN)
    
        self.L_Motor = Motor(dirPin=4, PWMPin=5)
        self.R_Motor = Motor(dirPin=7, PWMPin=6)
    
        self.mid_left_readings = []
        self.mid_right_readings = []
        self.front_left_readings = []
        self.front_right_readings = []

    def start(self):
        if (len(self.available_regions) == 0): #reset available destinations
             self.available_regions = [1, 2, 3, 4] 
        dest = self.available_regions.pop(0)

        if (dest == 1): #turn right
            self.lf_RHS()
            if (self.box_polarity == 0): #check bays
                self.check_bays()
                if (self.box_polarity == -1): #box should be dropped on the RHS   
                    pass #TODO Add inverse line following
                elif (self.box_polarity == 1): #box should be dropped on LHS
                    pass #TODO Add inverse line following to centre, then go LHS
                else:
                    pass #TODO Inverse line follow back to start
            else:
                pass #TODO Add box dropping code

        if (dest == 1): #turn right
            pass

        else: #wait for traffic light
            self.traffic_light();


    def traffic_light(self):
         pass

    def forward(self):
        self.L_Motor.Forward(60)
        self.R_Motor.Forward(60)
    
    def reverse(self):
        self.L_Motor.Reverse(42)
        self.R_Motor.Reverse(32)

    def turn_left(self):
        self.L_Motor.Forward(20)
        self.R_Motor.Forward(60)

    def turn_right(self):
        self.L_Motor.Forward(60)
        self.R_Motor.Forward(20)

    def stop(self):
        self.L_Motor.off()
        self.R_Motor.off()

    def turn_right_90(self):
        pass #TODO Add turning logic        

    def turn_left_90(self):
        pass #TODO Add turning logic

    def drop_box(self):
        #code to move forward, position properly and drop the box
        pass

    def follow_line(self, left_avg, right_avg):
    
            if left_avg > 0.5 and right_avg > 0.5:
                self.forward()
    
            elif left_avg > 0.5 and right_avg <= 0.5:
                self.turn_left()
    
            elif left_avg <= 0.5 and right_avg > 0.5:
                self.turn_right()
    
            else:
                self.stop()

    def moving_average(self, sensor, readings, window_size=5):
        value = sensor.value()
        readings.append(value)

        if len(readings) > window_size:
            readings.pop(0)

        return sum(readings) / len(readings)
    
    def read_sensors(self):
        mid_left = self.moving_average(self.IR_Mid_Left, self.mid_left_readings, 5)
        mid_right = self.moving_average(self.IR_Mid_Right, self.mid_right_readings, 5)
        front_left = self.moving_average(self.IR_Front_Left, self.front_left_readings, 5)
        front_right = self.moving_average(self.IR_Front_Right, self.front_right_readings, 5)

        return mid_left, mid_right, front_left, front_right

    def line_following_combined(self, desired_region, desired_stage): #for the lower regions only (currently)
        if (desired_stage == self.current_stage) and (desired_region == self.current_region): #agv is where it wants to be
            return 

        if (desired_region == 0) or (desired_stage == 0): #The start is the only place where either stage or region is zero, therefore both must be zero to find a valid state
            desired_region = 0
            desired_stage = 0 
        
        elif (desired_region != self.current_region):
            self.line_following_combined(0, 0) #return to the start, before then line following out again



        #Find number of junctions to stop at
        stop_count = abs(self.current_stage - desired_stage)
        if (desired_stage == 0): stop_count += 2 # +1 for bottom corner, +1 for boundary of start box


        #Turn the required direction
        if (self.current_stage == 0): #At centre, turn required direction
            if (desired_region == 1): self.turn_left_90()
            elif (desired_region == 2): self.turn_right_90()

        elif (self.current_stage > desired_stage): #Moving towards the centre 
            if (self.current_region == 1): self.turn_left_90()
            elif (self.current_region == 2): self.turn_right_90()

        elif (self.current_stage < desired_stage): #Moving away from the centre 
            if (self.current_region == 1): self.turn_right_90()
            elif (self.current_region == 2): self.turn_left_90()

        count = 0 #Junction counter
        turn = True #Track if turned recently
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()

            if ((front_left > 0.4) or (front_right > 0.4)) and (turn):
                count += 1
                turn = False

                if (count == stop_count): #At stopping junction
                    self.stop() #TODO Could also add code to turn into junction, but probs easier to do from calling code as it knows what direction to turn already
                    self.current_stage = desired_stage
                    self.current_region = desired_region
                    return

                elif (stop_count - count == 2) and (desired_stage == 0): #At the corners on the way to the centre
                    if (self.current_region == 1): self.turn_left_90()
                    elif (self.current_region == 2): self.turn_right_90()

                elif (self.current_stage == 0) and (count == 2): #At the corners going away from the centre
                    if (desired_region == 1): self.turn_right_90()
                    elif (desired_region == 2): self.turn_left_90()

            if (front_left < 0.2) or (front_right < 0.2):
                turn = True # Reset turn 

            self.follow_line(mid_left, mid_right) #Normal line following

            sleep(0.01)

        



    def inverse_lf_RHS(self, desired_stage):
        if (desired_stage == self.current_stage):
            return
        elif (desired_stage < self.current_stage):
            stop_count = self.current_stage - desired_stage
            if (desired_stage == 0): stop_count += 2 # +1 for bottom corner, +1 for boundary of start box
        else:
            pass #TODO Combine normal and inverse, by adding code to move to higher stage

        if (self.current_stage == 2) or (self.current_stage == 1): self.turn_right_90() #assume it leaves stage 3 facing 'down' line to the start, so for other stages turn
        
        turn = True #should the agv turn? (to stop turning twice at same junction)
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()

            if (front_right > 0.4) and (turn):
                stop_count -= 1
                turn = False

                if (stop_count == 1):
                    self.turn_left_90()
                    continue

                elif (count == stop_count):
                    self.turn_left_90()
                    self.stop()
                    return

            if (front_left < 0.2):
                turn = True #reset turn

            # Normal line following
            self.follow_line(mid_left, mid_right)

            sleep(0.01)
        

    def lf_RHS(self):
        self.turn_right_90()
        if (self.box_polarity == -1):
            stop_count = 3 #or 4 if 3 full TODO Add a tracker for which delivery spots are full, and check for empty spot

        else:
            stop_count = 5

        count = 0
        turn = True #should the agv turn? (to stop turning twice at same junction)
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()

            if (front_left > 0.4) and (turn):
                count += 1
                turn = False

                if (count == 1):
                    self.turn_left_90()
                    continue

                elif (count == stop_count):
                    self.turn_left_90()
                    self.stop()
                    return

            if (front_left < 0.2):
                turn = True #reset turn

            # Normal line following
            self.follow_line(mid_left, mid_right)

            sleep(0.01)

    def check_bays_LHS(self):
        #check each bay until found a box
        #when find a box, grab it
        #check the polarity of the box, and set box_polarity variable
        pass


#from tracemalloc import stop

from machine import Pin, PWM, Timer, ADC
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

class Servo:
    MIN_DUTY = 1638 # 0°
    MID_DUTY = 4915 # 135°
    MAX_DUTY = 8192 # 270°
    
    def __init__(self, ServoPin):
        self.servo = PWM(ServoPin)
        self.servo.freq(50)  # 50 Hz for servo
 
    # Convert angle (0–270) to duty
    def set_angle(self, angle):
       # Clamp angle
       if angle < 0:
           angle = 0
       if angle > 270:
           angle = 270
 
       duty = int(Servo.MIN_DUTY + (angle / 270) * (Servo.MAX_DUTY - Servo.MIN_DUTY))
       self.servo.duty_u16(duty)


class LF:
    def __init__(self):
        self.line_count = 0 #how many white lines have been passed
        self.box_polarity = 0 #0 = no box/neutral, 1 = north/left, -1 = south/right
        self.current_region = 0 # 0 = start, 1 = LHS, 2 = RHS, 3 = Top LHS, 4 = Top RHS
        self.available_regions = [1, 2, 3, 4]
        self.available_drop_points = [[], [1,2],[1,2],[],[]] #indexed by region, then stage --> only regions 1 and 2 have drop off points
        self.current_stage = 0
        self.prev_stage = 0
        self.MIN_DUTY = 1638 # 0°
        self.MID_DUTY = 4915 # 135°
        self.MAX_DUTY = 8192 # 270°

        self.IR_Mid_Left = Pin(19, Pin.IN)
        self.IR_Mid_Right = Pin(18, Pin.IN)
        self.IR_Front_Right = Pin(20, Pin.IN)
        self.IR_Front_Left = Pin(21, Pin.IN)
        self.Traffic_Light_Sensor = Pin(9, Pin.IN)
        
        self.stop_button = Pin(22, Pin.IN)
        self.stop_button.irq(handler=self.button_handler, trigger=Pin.IRQ_FALLING)

        self.servo = Servo(Pin(15))
        self.hall_sensor = ADC(Pin(28))
        
        self.Orange_LED = Pin(11, Pin.OUT)
        self.moving = True
        self.t = Timer(-1)
        self.t.init(mode=Timer.PERIODIC, freq=1, callback=self.flash)
    
        self.L_Motor = Motor(dirPin=4, PWMPin=5)
        self.R_Motor = Motor(dirPin=7, PWMPin=6)
    
        self.mid_left_readings = []
        self.mid_right_readings = []
        self.front_left_readings = []
        self.front_right_readings = []
        
    def button_handler(self, pin): #https://stackoverflow.com/questions/41272186/python-is-there-a-quick-way-to-break-out-of-all-functions-return-to-main-loop
        print(f"button: {pin}")
        self.Orange_LED.value(0)
        while True:
            self.stop()
            sleep(1)
        
                
            
    def flash(self, timer):
        if (self.moving): self.Orange_LED.toggle()

        

    def navigation_test(self):
        # self.servo.set_angle(85)
        self.line_following_combined_old(1,3)
        sleep(1)
        self.master_check_bays()
        # sleep(1)
        # self.line_following_combined_old(2,2)
        # sleep(1)
        # self.drop_box()
        # sleep(1)
        # self.line_following_combined_old(2,3)
        # sleep(1)
        # self.grabber_test_RHS()
        # sleep(1)
        self.line_following_combined_old(1,1)
        sleep(1)
        self.drop_box()
        sleep(1)
        self.line_following_combined_old(0,0)

    def turn_test(self):
        self.turn_right_90()
        sleep(1)
        self.turn_left_180()
        sleep(1)
        self.turn_left_90()
        sleep(1)
        self.turn_left_180()
        sleep(1)

    def start(self):
        ''' 
        Resetting available destinations and drop points only if restarting after finishing all boxes --> add later if fast enough
        if (len(self.available_regions) == 0): #reset available destinations
            self.available_regions = [1, 2, 3, 4] 
            self.available_drop_points = [[], [1,2],[1,2],[],[]] #indexed by region, then stage --> only regions 1 and 2 have drop off points

        '''
        self.moving = True
<<<<<<< HEAD
        self.available_regions = [1]
=======
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
        while (len(self.available_regions) > 0):
            dest = self.available_regions.pop(0)

            # self.line_following_combined(dest, 3) #Line follow to bays
            self.line_following_combined_old(dest, 3)
            self.master_check_bays() #Find/Grab box

            if (self.box_polarity == 1): #box to be dropped on RHS
                # self.line_following_combined(2, self.select_drop_point(2)) #line follow to the selected point
                self.line_following_combined_old(2, self.select_drop_point(2))
                # self.drop_box_RHS()
                self.drop_box_new()

            elif (self.box_polarity == -1): #box to be dropped on LHS
                #self.line_following_combined(1, self.select_drop_point(1)) #line follow to selected drop point
                self.line_following_combined_old(1, self.select_drop_point(1))
                # self.drop_box_LHS()
                self.drop_box_new()
        self.moving = False
<<<<<<< HEAD
        self.stop()
        return
        
=======
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855

            

            

    def traffic_light(self):
        light = False
        # Placeholder for traffic light detection logic
        # This function should return True if the light is green, False otherwise
        while True:
            reading = self.Traffic_Light_Sensor.value()
            if reading == 0:
                light = True
                break
            sleep(0.5)

    def select_drop_point(self, region):
        drop_points = self.available_drop_points[region] #Get the available drop points in the desired region

        if (len(drop_points) == 1): #if theres only one free drop point, use this one
            stage = drop_points[0]
            self.available_drop_points[region] = []
            return stage
        
        elif (len(drop_points) == 2): #2 drop points, so pick closest
            if (self.current_region == region): #On current side, so pick the top stage
                stage = max(drop_points)
            else: #On opposite stage, so passing through start, so use bottom stage
                stage = min(drop_points)

            self.available_drop_points[region].remove(stage) #remove the selected drop point
            return stage

        else: #Shouldn't ever have no drop points available (ie. more boxes than drop points)
            return 0 #If this happens, return to the start

    def forward(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(80)
    
    def reverse(self):
        self.L_Motor.Reverse(36)
        self.R_Motor.Reverse(32)

    def turn_left(self):
        self.L_Motor.Forward(30)
        self.R_Motor.Forward(80)

    def turn_right(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(30)

    def stop(self):
        self.L_Motor.off()
        self.R_Motor.off()

    def turn_right_90(self):
        self.L_Motor.Forward(83)
        self.R_Motor.Forward(20)
        sleep(2.4) 
        self.stop()
        
    def turn_left_90(self):
        self.L_Motor.Forward(20)
        self.R_Motor.Forward(84)
        sleep(2.95)
        self.stop()
        
    def turn_right_90_LF(self):
        self.L_Motor.Forward(85)
        self.R_Motor.Forward(20)
        sleep(2.0)
        self.reset_running_average()
        
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if (mid_right > 0 and mid_left > 0):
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
            if (mid_left > 0 and mid_right > 0):
                sleep(0.05)
                self.stop()
                return
    
    def turn_right_180_LF(self):
        self.L_Motor.Forward(62)
        self.R_Motor.Reverse(62)
        sleep(2.7)
        self.reset_running_average()
        
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if (mid_right > 0):
                sleep(0.05)
                self.stop()
                return
            
    def turn_left_180_LF(self):
        self.R_Motor.Forward(62)
        self.L_Motor.Reverse(62)
        sleep(3.1)
        self.reset_running_average()
        
        while True:
            mid_left, mid_right, _, _ = self.read_sensors()
            if (mid_left > 0):
                sleep(0.05)
                self.stop()
                return
    
    def grab_box(self):
        self.servo.set_angle(110)
        sleep(0.5)
        self.servo.set_angle(68)
        

    def release_box(self):
        self.servo.set_angle(68)
        sleep(0.5)
        self.servo.set_angle(110)

    def point_turn_left_at_center(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(80)
        sleep(0.8)
        self.L_Motor.Reverse(60)
        self.R_Motor.Forward(60)
        sleep(1.95)
        self.L_Motor.Reverse(60)
        self.R_Motor.Reverse(60)
<<<<<<< HEAD
        sleep(1.0)
=======
        sleep(1)
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
        self.stop()

    def point_turn_right_at_center(self):
        self.L_Motor.Forward(80)
        self.R_Motor.Forward(80)
        sleep(0.8)
        self.L_Motor.Forward(60)
        self.R_Motor.Reverse(60)
        sleep(1.35)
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
        sleep(3.3)
        self.stop()
    
    def turn_right_180(self):
        self.R_Motor.Reverse(62)
        self.L_Motor.Forward(62)
        sleep(2.85)
        self.stop()
        
    def reset_running_average(self):
        self.mid_left_readings = []
        self.mid_right_readings = []
        self.front_left_readings = []
        self.front_right_readings = []
    
    def reverse_line_follow(self, mid_left, mid_right):
        if (mid_left < 0.5 and mid_right > 0.5): #too far left
            self.L_Motor.Reverse(26)
            self.R_Motor.Reverse(32)
        elif (mid_right < 0.5 and mid_left > 0.5): #too far right    
            self.R_Motor.Reverse(22)
            self.L_Motor.Reverse(36)
        sleep(0.01)
        self.reverse()

    def drop_box_new(self):
        print(self.current_region, self.prev_stage)
        if (self.current_region == 2):
            if (self.prev_stage == 3):
                self.point_turn_right_at_center()
            else:
                self.point_turn_left_at_center()
        else:
            if (self.prev_stage == 3):
                self.point_turn_left_at_center()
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
<<<<<<< HEAD
        self.reverse()
        sleep(0.4)
        self.stop()
=======
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
        self.release_box()
        sleep(0.5)
        
        elapsed = 0
<<<<<<< HEAD
        self.reset_running_average()
=======
        self.mid_left_readings = []
        self.mid_right_readings = []
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.reverse()
            elapsed += 0.01
            sleep(0.01)

            self.reverse_line_follow(mid_left, mid_right)
            
<<<<<<< HEAD
            if (front_left > 0.5 or front_right > 0.5) and elapsed > 0.5:
=======
            if front_left > 0.5 or front_right > 0.5:
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
                self.stop()
                print("stopped")
                return
        
    
    
    def drop_box(self):
        print(self.current_region, self.prev_stage)
        if (self.current_region == 2):
            if (self.prev_stage == 3):
                self.point_turn_right_at_center()
            else:
                self.point_turn_left_at_center()
        else:
            if (self.prev_stage == 3):
                self.point_turn_left_at_center()
            else:
                self.point_turn_right_at_center()

        sleep(0.5)
        
        self.front_left_readings = []
        self.front_right_readings = []
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            if (front_left > 0.5) or (front_right > 0.5):
                self.stop()
                break
            sleep(0.01)

        self.stop()
        self.release_box()
        sleep(0.5)
        self.reverse()
        sleep(0.8)
        self.stop()
        self.turn_left_180()
        sleep(0.5)
        print("finishing turn")
        self.mid_left_readings = []
        self.mid_right_readings = []
        while True:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.reverse()
            print("reversing")
            if (mid_left > 0.5) and (mid_right > 0.5):
                sleep(0.5) #continue reversing a little longer
                self.stop()
                print("stopped")
                break
            sleep(0.01)
        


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

    def line_following_combined(self, desired_region, desired_stage): #for the lower regions only (currently) --> add check for trafic light for top regions
        if (desired_stage == self.current_stage) and (desired_region == self.current_region): #agv is where it wants to be
            return 

        if (desired_region == 0) or (desired_stage == 0): #The start is the only place where either stage or region is zero, therefore both must be zero to find a valid state
            desired_region = 0
            desired_stage = 0 
        
        elif (desired_region != self.current_region):
            prev_region = self.current_region
            self.line_following_combined(0, 0) #return to the start, before then line following out again
            if (prev_region == 1): #Turn to face up the ramp
                self.turn_left_90()
            elif (prev_region == 2):
                self.turn_right_90()


        if (desired_region > 2): #Going up the ramp
            self.traffic_light()
            count = 0 #Junction counter
            update = True #Track if updated recently
            while True:
                mid_left, mid_right, front_left, front_right = self.read_sensors()

                if ((front_left > 0.4) or (front_right > 0.4)) and (update):
                    count += 1
                    update = False
                    if (count == 2): #At stopping junction
                        self.stop() #TODO Could also add code to turn into junction, but probs easier to do from calling code as it knows what direction to turn already
                        self.current_stage = desired_stage
                        self.current_region = desired_region
                        return

                if (front_left < 0.2) or (front_right < 0.2):
                    turn = True # Reset turn 

                self.follow_line(mid_left, mid_right) #Normal line following

                sleep(0.01)

        else:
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

    def line_following_combined_old(self, desired_region, desired_stage): #for the lower regions only (currently) --> add check for trafic light for top regions
            self.prev_stage = self.current_stage
            self.front_left_readings = []
            self.front_right_readings = []
            if (desired_stage == self.current_stage) and (desired_region == self.current_region): #agv is where it wants to be
                return 
    
            if (desired_region == 0) or (desired_stage == 0): #The start is the only place where either stage or region is zero, therefore both must be zero to find a valid state
                desired_region = 0
                desired_stage = 0 
            
            elif (desired_region != self.current_region) and (self.current_region != 0):
                prev_region = self.current_region
                self.line_following_combined_old(0, 0) #return to the start, before then line following out again
                if (prev_region == 1): self.point_turn_left_at_center()
                elif (prev_region == 2): self.point_turn_right_at_center()
                self.prev_stage = 0


            print(f'Current Region: {self.current_region}, Desired Region: {desired_region}')
            print(f'Current Stage: {self.current_stage}, Desired Stage: {desired_stage}')
            #Find number of junctions to stop at
            stop_count = abs(self.current_stage - desired_stage)
            if (desired_region == 0) or (self.current_region == 0): stop_count += 2 # +1 for bottom corner, +1 for boundary of start box
            print(f'stop count: {stop_count}')

            #self.current_stage = desired_stage
            #self.current_region = desired_region

            
            #Turn the required direction
            if (self.current_stage == 0): #At centre, turn required direction
                if (desired_region == 1): 
                    self.point_turn_left_at_center()
                    turn_sensor = 3
                elif (desired_region == 2): 
                    self.point_turn_right_at_center()
                    turn_sensor = 2
                self.front_left_readings = []
                self.front_right_readings = []
                sleep(0.2)

    
            elif (self.current_stage > desired_stage): #Moving towards the centre 
                if (self.current_region == 1): 
                    if (self.current_stage != 3): self.turn_right_90()
                    turn_sensor = 2
                elif (self.current_region == 2): 
                    if (self.current_stage != 3): self.turn_left_90()
                    turn_sensor = 3
    
            elif (self.current_stage < desired_stage): #Moving away from the centre 
                if (self.current_region == 1): 
                    self.turn_left_90()
                    turn_sensor = 3
                elif (self.current_region == 2): 
                    self.turn_right_90()
                    turn_sensor = 2
    
            count = 0 #Junction counter
            turn = True #Track if turned recently
            while True:
                line_sensors = self.read_sensors() #mid_left, mid_right, front_left, front_right
                #print(f'front_left: {front_left}, front_right: {front_right}')

                if (line_sensors[turn_sensor] > 0.4) and (turn):
                    count += 1
                    turn = False
                    print(f'count: {count}')

    
                    if (count == stop_count): #At stopping junction
                        self.stop() #TODO Could also add code to turn into junction, but probs easier to do from calling code as it knows what direction to turn already
                        self.current_stage = desired_stage
                        self.current_region = desired_region
                        return
    
                    elif (stop_count - count == 2) and (desired_stage == 0): #At the corners on the way to the centre
                        if (self.current_region == 1): self.turn_left_90_LF()
                        elif (self.current_region == 2): self.turn_right_90_LF()
                        continue
    
                    elif (self.current_stage == 0) and (count == 2): #At the corners going away from the centre
                        if (desired_region == 1): self.turn_right_90_LF()
                        elif (desired_region == 2): self.turn_left_90_LF()
                        continue
    
                if (line_sensors[turn_sensor] < 0.2):
                    turn = True # Reset turn 
    
                self.follow_line(line_sensors[0], line_sensors[1]) #Normal line following

    
                sleep(0.01)

    def aligning(self):
        if (self.current_region == 1 or self.current_region == 4): #Far Left Bay or Ramp Right Bay
            self.point_turn_right_at_center()
        if (self.current_region == 2 or self.current_region == 3): #Far Right Bay or Ramp Left Bay
            self.point_turn_left_at_center()
        elapsed = 0
<<<<<<< HEAD
        time_dur = 2.75 #change if needing to get closer
=======
        time_dur = 2.7 #change if needing to get closer
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
        while elapsed < time_dur:
        
            mid_left, mid_right, front_left, front_right = self.read_sensors()
        
            self.follow_line(mid_left, mid_right)
        
            sleep(0.01)
            elapsed += 0.01
            
            if (mid_left < 0.5 and mid_right < 0.5):
                #self.forward()
                sleep(0.1)
                self.stop()
                sleep(0.5)
                return
        
        # Stop before turning around
        self.stop()
        sleep(0.5)


    def back_on_track(self):
        self.reverse()
        sleep(3)
        if (self.current_region == 1 or self.current_region == 4): #Far Left Bay or Ramp Right Bay
            self.turn_right_180_LF()
        if (self.current_region == 2 or self.current_region == 3): #Far Right Bay or Ramp Left Bay
            self.turn_left_180_LF()
        
        sleep(0.5)
        
        mid_left, mid_right, front_left, front_right = self.read_sensors()
        while front_right<0.5 and front_left<0.5:
        
            mid_left, mid_right, front_left, front_right = self.read_sensors()
        
            self.follow_line(mid_left, mid_right)
        
            sleep(0.01)
        
        self.stop()
        sleep(0.5)
    
    def next_junction(self):
        #this function assumes you are stopped (after detecting a junction) at the end of the route, then turn left/right,
        #line-follow until next junction, then stop and turn left/right

        if (self.current_region == 1 or self.current_region == 4): #Far Left Bay or Ramp Right Bay
            self.turn_right_90_LF()
            self.fast_reverse()
            sleep(1.5)
            self.stop()
            right_dir = True
            
        if (self.current_region == 2 or self.current_region == 3): #Far Right Bay or Ramp Left Bay
            self.turn_left_90_LF()
            self.fast_reverse()
            sleep(1.5)
            self.stop
            right_dir = False
        elapsed = 0
        time_dur = 2
        # Arbitrary time duration for safeguarding

        while elapsed < time_dur:
            front_left_readings = []
            front_right_readings = []
            mid_left, mid_right, front_left, front_right = self.read_sensors()
        
            self.follow_line(mid_left, mid_right)
        
            sleep(0.01)
            elapsed += 0.01
            if front_left > 0.5 or front_right > 0.5:
                break
        
        self.stop()
        sleep(0.5)
        
        




    def grabber_test_LHS(self):
        self.turn_right_90()
        self.stop()
        sleep(0.5)
        elapsed = 0
        time_dur = 1.1
        while elapsed < time_dur:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            print("elapsed: ", elapsed)
        
            sleep(0.01)
            elapsed += 0.01
        self.stop()
        sleep(0.5)
        self.grab_box()
        self.reverse()
        sleep(0.6)
        self.stop()
        self.turn_left_180()
        sleep(0.5)
        while front_left < 0.5:
            mid_left, mid_right, front_left, front_right = self.read_sensors()

            self.follow_line(mid_left, mid_right)
        self.stop()
        sleep(0.5)
        self.turn_left_90()   
        return

    def grabber_test_RHS(self):
        self.turn_left_90()
        self.stop()
        sleep(0.5)
        elapsed = 0
        time_dur = 1
        while elapsed < time_dur:
            mid_left, mid_right, front_left, front_right = self.read_sensors()
            self.follow_line(mid_left, mid_right)
            print("elapsed: ", elapsed)
        
            sleep(0.01)
            elapsed += 0.01
        #self.slow_forward()
        #sleep(0.1)
        self.stop()
        sleep(0.5)
        self.grab_box()
        self.reverse()
        sleep(2.5)
        self.stop()
        self.turn_left_180()
        sleep(0.5)
        while front_right < 0.5:
            mid_left, mid_right, front_left, front_right = self.read_sensors()

            self.follow_line(mid_left, mid_right)
        self.stop()
        sleep(0.5)
        self.turn_right_90()   
        return

        
    def hall_sensor_check(self):
        raw_value = self.hall_sensor.read_u16() - 39900
        if raw_value > 1200:
            self.box_polarity = 1
        elif raw_value < -1200:
            self.box_polarity = -1
        else:
            self.box_polarity = 0

    def master_check_bays(self):
        junction_count = 0
        self.box_polarity = 0
        switch = True
        while junction_count < 6:
            if self.box_polarity == 0: #no box has been found yet
                self.aligning()
                junction_count += 1
                sleep(3)
                self.hall_sensor_check()
            if self.box_polarity != 0: #TODO Replace with actual hall sensor reading
                self.grab_box()
            else:
                #no box has been found yet
                pass
            self.back_on_track()
            if self.box_polarity == 0 and junction_count != 6: #no box has been found yet
                self.next_junction() #no box has been found yet
            elif self.box_polarity != 0: #box has been found
                break
        if self.current_region == 1 or self.current_region == 4:
<<<<<<< HEAD
            self.fast_reverse()
            sleep(0.5)
            self.turn_left_90()
            self.fast_reverse()
            sleep(0.8)
            self.stop()
        if self.current_region == 2 or self.current_region == 3:
            self.fast_reverse()
            sleep(0.5)
            self.turn_right_90()
            self.fast_reverse()
=======
            self.fast_reverse()
            sleep(0.7)
            self.point_turn_left_at_center()
            self.fast_reverse()
            sleep(0.8)
            self.stop()
        if self.current_region == 2 or self.current_region == 3:
            self.fast_reverse()
            sleep(0.7)
            self.point_turn_right_at_center()
            self.fast_reverse()
>>>>>>> b49583f3368fa7ea2bafcae8af694ead7c4c5855
            sleep(0.8)
            self.stop()
            sleep(2)
            
        turn_at_count = junction_count-1
        if (junction_count < 2): turn_at_count -= 1
        
        self.stop()
        sleep(0.5)
        while turn_at_count > 0:
            
            mid_left, mid_right, front_left, front_right = self.read_sensors()
        
            self.follow_line(mid_left, mid_right)
        
            sleep(0.01)
            if switch and (front_left > 0.5 or front_right > 0.5):
                turn_at_count -= 1
                switch = False
            if front_left < 0.2 and front_right < 0.2:
                switch = True # Reset turn

        if turn_at_count == 0:
            self.stop()
            sleep(0.5)
           
        
        




        
        #check each bay until found a box
        #when find a box, grab it
        #check the polarity of the box, and set box_polarity variable
        pass




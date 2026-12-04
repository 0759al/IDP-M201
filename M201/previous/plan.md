# IDP-M201

def right_turn():
right_motor.reverse()
left_motor.run()

def left_turn():
left_motor.reverse()
right_motor.run()


move (0.5)
#enter state 1 of line following to carpark
white_counter = 0
while state_1 is True and white_counter < 3:
  right_motor.run()
  left_motor.run()
  sleep(0.3)
  while IR_sensor_left_front.reading > 0.8 and IR_sensor_right_front.reading < 0.1:
   right_motor.run()
   left_motor.reverse()
   sleep(0.2)
  while IR_sensor_right_front.reading > 0.8 and IR_sensor_left_front.reading < 0.1:
   left_motor.run()
   right_motor.reverse()
   sleep(0.2)
  if IR_sensor_left_rear.reading > 0.8:
    white_counter += 1
    left_motor.reverse()
    right_motor.run()
    sleep (0.5)

if white_counter = 3:
#enter state 2 of finding the boxes

while state_2 is True:
  right_motor.run()
  left_motor.run()
  sleep(0.1)
  if IR_sensor_left_rear.reading > 0.8:
  #enter state 3

while state_3 is True:
  left_turn()
  if range_sensor.reading < 30:
    #enter state 4 of getting box
  

  

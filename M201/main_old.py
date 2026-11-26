# import Line_Following as lf

# lf.master_line_following()
'''
import actual_ToF_Sensor_Test as ToF
ToF.test_vl53l0x()
'''
"""
import Line_Following_Middle_Ramp as lfmr
lfmr.master_line_following()
"""
'''
import Line_Following_RHS as lf
lf.master_line_following()
'''

import LF_State_Combined
from time import sleep
from machine import Pin

def start_function(pin=0):
    lf = LF_State_Combined.LF()


    # lf.L_Motor.off()
    # lf.R_Motor.off()
    #lf.turn_left_90()
    #sleep(1)
    #lf.turn_right_90()
    #lf.turn_test()

    lf.servo.set_angle(110)
    # sleep(2)
    # lf.servo.set_angle(68)

    
    # lf.navigation_test()

    lf.start()

    #lf.grabber_test_RHS()

    
    # for i in range(7):
    #     lf.servo.set_angle(80-5*i)
    #     sleep(0.1)
        
    # sleep(1)
    # #lf.release_box()
    # lf.servo.set_angle(83)
    

    # for i in range(2):
    #     lf.grab_box()
    #     sleep(1)
    #     lf.release_box()
    #     sleep(1)
    

start_button = Pin(22, Pin.IN)
start_button.irq(handler=start_function, trigger=Pin.IRQ_FALLING)

start_function()







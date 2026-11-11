try:
    # 1. Turn left until both front sensors average > 0.7
    while True:
        left_avg = moving_average(IR_Mid_Left, left_readings, 10)
        right_avg = moving_average(IR_Mid_Right, right_readings, 10)
        if left_avg > 0.7 and right_avg > 0.7:
            L_Motor.off()
            R_Motor.off()
            break
        L_Motor.Reverse(30)
        R_Motor.Forward(30)
        sleep(0.01)

    # 2. Follow the line and count rear-left white marks
    counter = 0
    switch = True

    while counter < 3:
        line_following()
        rear_avg = moving_average(IR_Front_Left, front_left_readings, 10)

        if rear_avg > 0.7 and switch:
            counter += 1
            switch = False
            print("Counter:", counter)

        if rear_avg < 0.2:
            switch = True

        sleep(0.01)

# The navigation code used for the grab test.
    def navigation_grab_test(self, desired_region, desired_stage):
        self.check_stop()
        self.prev_stage = self.current_stage
        self.front_left_readings = []
        self.front_right_readings = []
        if (desired_stage == self.current_stage) and (
            desired_region == self.current_region
        ):
            return
        if (desired_region == 0) or (desired_stage == 0):
            desired_region = 0
            desired_stage = 0
        elif (desired_region != self.current_region) and (self.current_region != 0):
            prev_region = self.current_region
            self.navigation_grab_test(0, 0)
            if prev_region == 1:
                self.point_turn_left_at_center()
            elif prev_region == 2:
                self.point_turn_right_at_center()
            self.prev_stage = 0
        print(
            f"Current Region: {self.current_region}, "
            f"Desired Region: {desired_region}"
        )
        print(
            f"Current Stage: {self.current_stage}, " f"Desired Stage: {desired_stage}"
        )
        stop_count = abs(self.current_stage - desired_stage)
        if (desired_region == 0) or (self.current_region == 0):
            stop_count += 2
        print(f"stop count: {stop_count}")
        if self.current_stage == 0:
            if desired_region == 1:
                self.point_turn_left_at_center()
                turn_sensor = 3
            elif desired_region == 2:
                self.point_turn_right_at_center()
                turn_sensor = 2
            self.front_left_readings = []
            self.front_right_readings = []
            sleep(0.2)
        elif self.current_stage > desired_stage:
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
        count = 0
        turn = True
        while True:
            line_sensors = self.read_sensors()
            if (line_sensors[turn_sensor] > 0.4) and (turn):
                count += 1
                turn = False
                print(f"count: {count}")
                if count == stop_count:
                    self.stop()
                    self.current_stage = desired_stage
                    self.current_region = desired_region
                    return
                elif (stop_count - count == 2) and (desired_stage == 0):
                    if self.current_region == 1:
                        self.turn_left_90_LF()
                    elif self.current_region == 2:
                        self.turn_right_90_LF()
                    continue
                elif (self.current_stage == 0) and (count == 2):
                    if desired_region == 1:
                        self.turn_right_90_LF()
                    elif desired_region == 2:
                        self.turn_left_90_LF()
                    continue
            if line_sensors[turn_sensor] < 0.2:
                turn = True
            self.follow_line(line_sensors[0], line_sensors[1])
            sleep(0.01)
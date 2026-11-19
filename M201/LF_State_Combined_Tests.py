#from LF_State_Combined import LF


class LF():
    def __init__(self):
            self.line_count = 0 #how many white lines have been passed
            self.box_polarity = 0 #0 = no box/neutral, 1 = north/left, -1 = south/right
            self.current_region = 0 # 0 = start, 1 = LHS, 2 = RHS, 3 = Top LHS, 4 = Top RHS
            self.available_regions = [1, 2, 3, 4]
            self.available_drop_points = [[], [1,2],[1,2],[],[]] #indexed by region, then stage --> only regions 1 and 2 have drop off points
            self.current_stage = 0
    
        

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



lf = LF()
lf.current_region = 2
print(lf.select_drop_point(2))
print(lf.select_drop_point(2))
lf.current_region = 1
print(lf.select_drop_point(1))
print(lf.select_drop_point(2))
print(lf.select_drop_point(0))
import math
from time import ticks_diff, ticks_us



class JuncionDetection:
    def __init__(self, path: list, threshold = 0.15):
        self.path = path
        self.threshold = threshold
        self.sensor_activation = [0.0]*7
        self.junction_detection_time = 25_000

        self.dt = 0

        self.node_pos = {
            "START": (1.67312, 0.52371),
            "P1": (1.68229, 0.98222),
            "P2": (2.08578, 0.97305),
            "P3": (2.47371, 0.97237),
            "P5": (1.68229, 1.55076),
            "R1": (0.89974, 0.64004),
            "1": (3.15868, 0.95471),
            "W5": (2.07660, 1.33068),
            "P6": (0.91323, 1.55751),
            "W1": (0.33307, 1.56426),
            "P9": (2.48009, 1.84421),
            "R2": (2.84295, 1.83548),
            "P10": (1.68904, 2.13768),
            "P8": (2.47833, 2.12164),
            "W2": (1.24379, 2.30633),
            "P11": (0.91323, 2.28609),
            "P13": (2.47519, 2.58767),
            "W3": (2.85003, 2.59794),
            "P12": (2.46912, 2.94687),
            "P14": (0.90649, 3.03491),
            "R5": (0.33307, 3.05515),
            "P21": (2.91165, 3.82002),
            "W4": (3.06569, 3.80976),
            "P16": (1.68229, 3.49365),
            "P20": (2.03984, 3.83095),
            "P17": (1.45967, 3.60158),
            "P18": (1.33149, 3.85119),
            "2": (0.04129, 3.85597),
            "P19": (1.42594, 4.1008),
            "P22": (1.06393, 4.45821),
            "R4": (0.69341, 4.45674),
            "P24": (2.42897, 4.75969),
            "R3": (2.44438, 4.38999),
            "P25": (2.91678, 4.75456)
        }

        self.path_position = 1

    def get_dt(self):
        dt = ticks_diff(ticks_us(), self.last_check_time, )
        self.last_check_time = ticks_us()
        return dt

    def check_junction(self, readings: list, dt_us: int):
        active = [False, False, False, False, False, False, False]

        for i, adc in enumerate(readings):
            if adc > self.threshold:
                self.sensor_activation[i] += dt_us
            else:
                self.sensor_activation[i] = 0
            if self.sensor_activation[i] > self.junction_detection_time:
                active[i] = True

        #
        # print([int(i) for i in active])

        if (active[0] and active[1]) or (active[5] and active[6]) or (active[2] and active[3] and active[4]):
            return True
        else: return False

    def get_turn_angle(self, p1, p2, p3):
            """
            Returns the angle to turn given three points in 2D:
                p1: the point the robot came from (previous node)
                p2: the point the robot is standing on (current node)
                p3: the point the robot wants to go to (next node)
            """
            v1 = (p2[0] - p1[0], p2[1] - p1[1])
            v2 = (p3[0] - p2[0], p3[1] - p2[1])
    
            cross = v1[0] * v2[1] - v1[1] * v2[0] # compute turn direction
            dot = v1[0] * v2[0] + v1[1] * v2[1] # dot product
    
            angle = math.degrees(math.atan2(cross, dot))
    
            return angle

    def next_node(self):
        self.path_position += 1
        self.sensor_activation = [0.0]*7
        return self.path[self.path_position]
    def current_node(self):
        return self.path[self.path_position]

    def get_angle_to_next_node(self):
        angle_delta = self.get_turn_angle(
            self.node_pos[self.path[self.path_position-1]], 
            self.node_pos[self.path[self.path_position]], 
            self.node_pos[self.path[self.path_position+1]]
            )
        return angle_delta
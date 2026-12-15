from PIL import Image
import pygame as pg
from PID_simulated import PID
from time import sleep
import math
from random import randrange


pg.init()
screen_scale = 2
screen_size = pg.Vector2(330, 500) * screen_scale
screen = pg.display.set_mode(screen_size)
clock = pg.time.Clock()
running = True
FPS = 250
dt = 1/FPS


### FROM graph.py ####################################################

# list of edges given as a tuple of 2 nodes an an edge weight which represents the distance between the nodes
# (node_1, node_2, edge_weight)
weighted_edge_list = [
    ('START', 'P1', 0.46),
    ('P1', 'P2', 0.40),
    ('P2', 'W5', 0.36),
    ('P2', 'P3', 0.39),
    ('P3', '1', 0.69),
    ('P3', 'P9', 0.87),
    ('P9', 'R2', 0.36),
    ('P9', 'P8', 0.28),
    ('P8', 'P13', 0.47),
    ('P13', 'W3', 0.37),
    ('P13', 'P21', 1.37),
    ('P21', 'W4', 0.15),
    ('P21', 'P25', 0.93),
    ('P25', 'P24', 0.49),
    ('P24', 'P22', 1.57),
    ('P22', 'R4', 0.37),
    ('P22', 'P19', 0.51),
    ('P19', 'P20', 0.88),
    ('P19', 'P18', 0.28),
    ('P18', 'P17', 0.30),
    ('P17', 'P16', 0.24),
    ('P16', 'P20', 0.53),
    ('P21', 'P20', 0.87),
    ('P10', 'P16', 1.36),
    ('P5', 'P10', 0.59),
    ('P1', 'P5', 0.57),
    ('P10', 'P8', 0.79),
    ('P5', 'P6', 0.77),
    ('P6', 'W1', 0.58),
    ('P6', 'R1', 0.92),
    ('P6', 'P11', 0.73),
    ('P11', 'W2', 0.33),
    ('P11', 'P14', 0.75),
    ('P14', 'R5', 0.57),
    ('P14', 'P17', 0.79),
    ('P24', 'R3', 0.37),
    ('P18', '2', 1.29)
]

# list of node positions (used for visual drawing only)
node_pos = {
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

# extract list of nodes from weighted edge list
nodes = []
for edge in weighted_edge_list:
    nodes.append(edge[0])
    nodes.append(edge[1])

# remove duplicated from node list
nodes = list(set(nodes))

adj_dict = {}

for node in nodes:
    adj_dict[node] = []

for edge in weighted_edge_list:
    adj_dict[edge[0]].append((edge[1], edge[2]))
    adj_dict[edge[1]].append((edge[0], edge[2]))

#########################################################33


def xy_to_screen(v: pg.Vector2):
    v = v*100*screen_scale
    return pg.Vector2((v.x, v.y*(-1)+screen.get_height()))

blurred_track_image_path = "blurred.png"
#blurred_track_image_path = "PID_test_blurred.png"
blurred_track_image_PIL = Image.open(blurred_track_image_path).convert("RGB")

def get_adc_xy(x, y):
    try:
        r, g, b = blurred_track_image_PIL.getpixel((int(x), int(y)))

        value = (r/255 + g/255 + b/255)/3 * 65_535
        return int(value)
    except:
        return 65_535

def mouse_pos():
    return pg.mouse.get_pos()

track_image_path = "high_contrast.png"
#track_image_path = "PID_test.png"

track_image_pg = pg.image.load(track_image_path)
track_image_pg = pg.transform.scale(track_image_pg, screen_size)


class Robot:
    def __init__(self, speed: float, x: float, y: float, threshold=40000, width=0.18, length=0.25, rng=1):
        self.speed = speed
        self.pos = pg.Vector2(x, y)
        self.angle = 0
        self.width = width
        self.length = length
        self.threshold = threshold

        # "random number generator" for simulating real-life inaccuracies
        self.rng = rng

        # initialize the PID controller for line-following
        self.pid = PID(
            kp=15, 
            ki=0, 
            kd=0, 
            target=0
        )

        # sensor positions relative to the front of the robot
        self.sensors = [
                    pg.Vector2(-0.12, 0.04),
                    pg.Vector2(-0.06, 0.04),
                    pg.Vector2(0.0, 0.04),  
                    pg.Vector2(0.06, 0.04),
                    pg.Vector2(0.12, 0.04)
                ]
        self.number_of_sensors = len(self.sensors)

        # array to keep track of how long each sensor has been below the threshold
        self.sensor_activation = [0.0]*self.number_of_sensors 
        self.junction_detection_time = 4 # frames

        self.transitioning = False
        self.angle_target = 0
        self.position_target = pg.Vector2(0, 0)

        # path given by the names of nodes in the graph
        self.path_position = 1
        self.path = [
                "START",
                "P1",
                "P2",
                "P3",
                "P2",
                "W5",
                "P2",
                "P1",
                "P5",
                "P10",
                "P16",
                "P17",
                "P18",
                "P19",
                "P22",
                "R4",
                "P22",
                "P24",
                "R3",
                "P24",
                "P25",
                "P21",
                "W4",
                "P21",
                "P13",
                "W3",
                "P13",
                "P8",
                "P9",
                "R2",
                "P9",
                "P8",
                "P10",
                "P5",
                "P6",
                "W1",
                "P6",
                "R1",
                "P6",
                "P11",
                "W2",
                "P11",
                "P14",
                "R5",
                "END"
            ]

        self.finished = False
        self.pos = pg.Vector2(node_pos[self.path[self.path_position-1]])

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

    def get_sensors_xy(self):
        front_of_robot = self.pos + pg.Vector2(0, self.length/2).rotate(self.angle)
        return [front_of_robot + v.rotate(self.angle) for v in self.sensors]

    def read_adc(self):
        readings = []
        for i in self.get_sensors_xy():
            pos = (xy_to_screen(i)*10)/screen_scale
            readings.append(get_adc_xy(pos.x, pos.y))
        return readings

    def check_for_junction(self):
        readings = self.read_adc()
        active = [False, False, False, False, False, False, False]

        for i, adc in enumerate(readings):
            if adc < self.threshold:
                self.sensor_activation[i] += 1
            else:
                self.sensor_activation[i] = 0
            if self.sensor_activation[i] > self.junction_detection_time:
                active[i] = True

        if (active[0] and active[1]) or (active[3] and active[4]) or (active[1] and active[2] and active[3]):
            return True
        else: return False
    
    def draw(self):
        top_right = pg.Vector2(self.width/2, self.length/2).rotate(self.angle)
        top_left = pg.Vector2(-self.width/2, self.length/2).rotate(self.angle)
        bottom_right = pg.Vector2(self.width/2, -self.length/2).rotate(self.angle)
        bottom_left = pg.Vector2(-self.width/2, -self.length/2).rotate(self.angle)
        corners = [xy_to_screen(v + self.pos) for v in (top_right, top_left, bottom_left, bottom_right)]

        triangle = [
            xy_to_screen(self.pos + pg.Vector2(0.0, 0.1).rotate(self.angle)),
            xy_to_screen(self.pos + pg.Vector2(0.05, -0.05).rotate(self.angle)),
            xy_to_screen(self.pos + pg.Vector2(-0.05, -0.05).rotate(self.angle))
        ]

        adc_readings = self.read_adc()
        for i, sensor in enumerate(self.get_sensors_xy()):
            if adc_readings[i] > self.threshold: 
                color = (0, 0, 255) 
            else:
                color = (255, 0, 0)
            pg.draw.circle(screen, color, xy_to_screen(sensor), 3)

        if self.transitioning: col = (0, 255, 0) 
        else: col = (255, 0, 0)

        pg.draw.polygon(screen, col, triangle)
        pg.draw.polygon(screen, col, corners, 3)

    def transition(self):
        if self.pos != self.position_target:
            v = self.position_target - self.pos
            v = v.normalize()

            self.pos += v*self.speed
            if self.pos.distance_to(self.position_target) < self.speed:
                self.pos = self.position_target.copy()
        elif self.angle_target != self.angle:
            if self.angle_target > self.angle:
                self.angle += 1
            else:
                self.angle -= 1

            if abs(self.angle_target-self.angle) < 1:
                self.angle = self.angle_target
        else:
            self.transitioning = False
            sleep(0.15)
            
    def update(self):
        if not self.finished:
            if self.transitioning:
                self.transition()
                
            elif self.check_for_junction() == False:
                self.pos += pg.Vector2(0, 1).rotate(self.angle) * self.speed
                readings = self.read_adc()
                pid = self.pid.PID_update(self.pid.deviance(readings[1], readings[2], readings[3]))
                self.angle -= pid

            else:

                if self.path[self.path_position+1] == "END":
                    self.finished = True
                else:
                    self.sensor_activation = [0.0]*self.number_of_sensors 
                    print(f"junction {self.path[self.path_position]}")

                    angle_delta = self.get_turn_angle(
                        node_pos[self.path[self.path_position-1]], 
                        node_pos[self.path[self.path_position]], 
                        node_pos[self.path[self.path_position+1]]
                        )

                    self.angle_target = self.angle + angle_delta + randrange(-self.rng, self.rng)
                    self.position_target = self.pos + pg.Vector2(0, 1).rotate(self.angle) * (self.length/2+0.04)

                    print(self.angle_target)
                    print(self.position_target)

                    self.path_position += 1

                    self.transitioning = True
                    sleep(0.15)
   
          


start_x, start_y = node_pos['START']
robot = Robot(0.005, start_x, start_y)


while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    # display track image
    screen.blit(track_image_pg)

    mouse_x, mouse_y = mouse_pos()
    scaled_mouse_x, scaled_mouse_y = (mouse_x*10)/screen_scale, (mouse_y*10)/screen_scale

    robot.draw()
    robot.update()

    #get_adc_xy(mouse_x, mouse_y)
    pg.display.flip()

    clock.tick(FPS)

pg.quit()
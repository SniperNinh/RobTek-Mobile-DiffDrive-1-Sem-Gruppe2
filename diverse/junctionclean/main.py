from diff_drive2 import DifferentialDrive
from stepper_motor_faster import StepperMotor
from PID2 import PID
from multiplexer import MUX
#from WiFiHandler import WifiHandler
from machine import freq
from time import sleep_us, sleep
import gc
from junction_detection import JuncionDetection
from electromagnetTestsAndPractice import Electromagnet
from PickupAndDropHandler import pickupAndDropHandler

electromagnet = Electromagnet("GP5", freq=16000)
pickup_handler = pickupAndDropHandler(electromagnet)
timeToDrop = False
# force garbage collect to clean the heap
gc.collect()


"""Tuning"""
pwm = 0.4
Microsteps = None
Delay = 700
max_pwm = int((2**16-1) * pwm)


mux = MUX(15, 14, 13, 28)
# init motors and modes
motor1 = StepperMotor([0, 1, 2, 3], pwm_pct=pwm, frequency=25_000)
motor2 = StepperMotor([4, 5, 6, 7], pwm_pct=pwm, frequency=25_000)

#init PID
pid = PID(kp = 1, ki = 0.0, kd = 0.0, target = 0, mux=mux)

#init Controller object
#controller = WifiHandler("Redmi 9", "mr meowa", "10.230.172.167")
# init differential drive object
robot = DifferentialDrive(
    motor1, 
    motor2, 
    pid, 
    wheelbase=238, 
    wheel_dia=84, 
    steps_per_rev=400, 
    pid_period_us=1000,  
    min_delay=500
)

robot._PIDorControllerinnit()


path_with_angles = [
    ("START", None),
    ("P1", None),
    ("P2", None),
    ("P3", None),
    ("1", None),
    ("P3", None),
    ("P9", None),
    ("P8", None),
    ("P13", None),
    ("P12", None),
    ("P15", None),
    ("P21", None),
    ("W4", None),
    ("P21", None),
    ("P15", None),
    ("P12", None),
    ("P13", None),
    ("W3", None),
    ("P13", None),
    ("P8", None),
    ("P9", None),
    ("P3", None),
    ("P2", None),
    ("W5", None),
    ("P2", None),
    ("P1", None),
    ("P5", None),
    ("P6", None),
    ("W1", None),
    ("P6", None),
    ("P11", None),
    ("W2", None),
    ("P11", None),
    ("P14", None),
    ("P17", None),
    ("P18", None),
    ("2", None),
    ("P18", None),
    ("P19", None),
    ("P22", None),
    ("R4", None),
    ("P22", None),
    ("P24", None),
    ("R3", None),
    ("P24", None),
    ("P25", None),
    ("P21", None),
    ("P15", None),
    ("P12", None),
    ("P13", None),
    ("P8", None),
    ("P9", None),
    ("R2", None),
    ("P9", None),
    ("P8", None),
    ("P10", None),
    ("P5", None),
    ("P6", None),
    ("R1", None),
    ("P6", None),
    ("P11", None),
    ("P14", None),
    ("R5", None)
]

path_with_angles = [("R1", None), ("P6", None), ("W1", None), ("P6", None), ("P11", None), ("W2", None)]


path = [i[0] for i in path_with_angles]
angles = [i[1] for i in path_with_angles]

print("HELLO WORLD")


junction_detect = JuncionDetection(path)
def turnForMagnet(self):
    current_node = junction_detect.current_node()
    if current_node == "1" or current_node == "2":
        robot.turn_in_place(180, Delay*2)
        sleep(0.2)
        robot.drive_distance(-20, Delay*2)
        robot.turn_in_place(-6, Delay*2)
        pickup_handler.pickupWhite()

def onDropLocation(self):
    current_node = junction_detect.current_node()
    if current_node.contains("W") or current_node.contains("R"):
        robot.drive_distance(120, Delay*2)
        robot.turn_in_place(-160, Delay*2)
        pickup_handler.dropOffWhite()
        pickup_handler.dropservoreset()
        sleep(0.5)
        robot.turn_in_place(160, Delay*2)
        robot.drive_distance(-120, Delay*2)


motor1.stop()
motor2.stop()


current_node = ""

try:
    while True:
        if junction_detect.check_junction(pid.readings, Delay) == False:
            robot.runPID(max_pwm)
            sleep_us(Delay)
        else:
            angle_from_list = angles[junction_detect.path_position]
            if angle_from_list != None:
                angle = angle_from_list
            else:
                angle = junction_detect.get_angle_to_next_node()
            if junction_detect.current_node().contains("W") or junction_detect.current_node().contains("R"):
                onDropLocation(robot)
            if junction_detect.current_node() == "1":
                turnForMagnet(robot)
            else:
                print(f"not here yet, next node: {junction_detect.current_node()}")
            
            print(f"JUNCTION HERE!  angle: {angle}   node: {junction_detect.current_node()}")

            sleep(0.2)
            motor2.pwm_pct = max_pwm
            motor1.pwm_pct = max_pwm
            robot.drive_distance(240, Delay*2)
            
            sleep(0.2)
            
            robot.turn_in_place(angle, Delay*2)

            sleep(0.2)

            robot.drive_distance(-100, Delay*2)
            
            sleep(0.2)
            
            current_node = junction_detect.next_node()
finally:
    print("stopping")
    robot._PID_Controller_stop()
    motor1.stop()
    motor2.stop()


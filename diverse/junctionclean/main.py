from diff_drive2 import DifferentialDrive
from stepper_motor_faster import StepperMotor
from PID2 import PID
from multiplexer import MUX
#from WiFiHandler import WifiHandler
from machine import freq
from time import sleep_us, sleep
import gc
from junction_detection import JuncionDetection

# force garbage collect to clean the heap
gc.collect()


"""Tuning"""
pwm = 0.3
Microsteps = None
Delay = 800
max_pwm = int((2**16-1) * pwm)


mux = MUX(22, 19, 18, 28)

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


path = [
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


print("HELLO WORLD")


junction_detect = JuncionDetection(path)


motor1.stop()
motor2.stop()


try:
    while True:
        if junction_detect.check_junction(pid.readings, Delay) == False:
            robot.runPID(max_pwm)
            sleep_us(Delay)
        else:
            angle = junction_detect.get_angle_to_next_node()
            print(f"JUNCTION HERE!  angle: {angle}")

            sleep(0.2)
            motor2.pwm_pct = max_pwm
            motor1.pwm_pct = max_pwm
            robot.drive_distance(240, Delay*2)
            
            sleep(0.2)
            
            robot.turn_in_place(angle, Delay*2)

            sleep(0.2)

            robot.drive_distance(-120, Delay*2)
            
            sleep(0.2)
            
            junction_detect.next_node()
finally:
    print("stopping")
    robot._PID_Controller_stop()
    motor1.stop()
    motor2.stop()


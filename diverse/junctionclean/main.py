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
pwm = 0.0
Microsteps = None
Delay = 800
max_pwm = int((2**16-1) * pwm)


mux = MUX(22, 19, 18, 28)

# init motors and modes
motor1 = StepperMotor([0, 1, 2, 3], pwm_pct=pwm, frequency=25_000)
motor2 = StepperMotor([4, 5, 6, 7], pwm_pct=pwm, frequency=25_000)

#init PID
pid = PID(kp = 1.1, ki = 0.0, kd = 0.0, target = 0, mux=mux)

#init Controller object
#controller = WifiHandler("Redmi 9", "mr meowa", "10.230.172.167")
# init differential drive object
robot = DifferentialDrive(
    motor1, 
    motor2, 
    pid, 
    wheelbase=238, 
    wheel_dia=87, 
    steps_per_rev=200, 
    pid_period_us=1000,  
    min_delay=500
)

robot._PIDorControllerinnit()


path = ["R1", "P6", "P11", "W2"]


print("HELLO WORLD")


junction_detect = JuncionDetection(
    mux,
    path
)

try:
    while True:
        readings = pid.adjust_sensor_readings(mux.get_sensor_output())
        if junction_detect.check_junction(readings, Delay) == False:
            robot.runPID(max_pwm)
            sleep_us(Delay)
        else:
            sleep(0.5)
            robot.turn_in_place(junction_detect.get_angle_to_next_node(), Delay)
            junction_detect.next_node()
            sleep(0.5)
finally:
    robot._PID_Controller_stop()
    motor1.stop()
    motor2.stop()
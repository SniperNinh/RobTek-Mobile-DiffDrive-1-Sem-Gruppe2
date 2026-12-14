from diff_drive2 import DifferentialDrive
from stepper_motor_faster import StepperMotor
from PID import PID
from multiplexer import MUX

from machine import ADC
from time import sleep_us, sleep
import gc


"""Tuning"""
pwm = 1
stepmode = "full"
Microsteps = None
Delay = 20

mux = MUX(22, 19, 18, 28)
max_pwm = (2**16-1) * pwm

# init motors and modes
motor1 = StepperMotor([0, 1, 2, 3], pwm_pct=pwm, frequency=25_000)
motor2 = StepperMotor([4, 5, 6, 7], pwm_pct=pwm, frequency=25_000)

#init PID
pid = PID(kp = 0.5, ki = 0, kd = 10, target = 0, mux=mux)

# init differential drive object
robot = DifferentialDrive(motor1, motor2, pid, pid_period_us=1000, min_delay=500)

robot._PIDorControllerinnit()
motor1.start_step()
motor2.start_step()
try:
    while True:
        robot.runPID(max_pwm)
        sleep_us(Delay)
finally:
    robot._PID_Controller_stop()
    motor1.stop()
    motor2.stop()




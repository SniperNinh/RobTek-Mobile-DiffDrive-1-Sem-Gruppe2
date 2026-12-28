from diff_drive2 import DifferentialDrive
from stepper_motor_faster import StepperMotor
from PID2 import PID
from multiplexer import MUX
from time import ticks_us, ticks_add, ticks_diff

from machine import ADC, freq
from time import sleep_us, sleep
import gc

freq(250_000_000)

"""Tuning"""
pwm = 1
pwm = 1
stepmode = "full"
Microsteps = None
Delay = 400

mux = MUX(22, 19, 18, 28)
max_pwm = (2**16-1) * pwm
max_pwm = (2**16-1) * pwm

# init motors and modes
motor1 = StepperMotor([0, 1, 2, 3], pwm_pct=pwm, frequency=25_000)
motor2 = StepperMotor([4, 5, 6, 7], pwm_pct=pwm, frequency=25_000)

#init PID
pid = PID(kp = 0.7, ki = 0, kd = 16, target = 0, mux=mux)

# init differential drive object
robot = DifferentialDrive(motor1, motor2, pid, pid_period_us=0, min_delay=500)

robot._PIDorControllerinnit()
motor1.start_step()
motor2.start_step()


PERIOD = 500                      # µs per loop, the whole loop, not an extra wait
next_t = ticks_us()
late = 0                          # counts loops that took longer than PERIOD

robot.scale = 0.5


def run(next_t):
    robot.runPID()            # use runPID(max_pwm) if your version still takes it
    next_t = ticks_add(next_t, int(Delay * (1/robot.scale)))
    if ticks_diff(next_t, ticks_us()) < 0:      # this loop overran its slot
        next_t = ticks_us()                      # don't try to catch up with a burst
    while ticks_diff(next_t, ticks_us()) > 0:
        pass 


def tick():
    global next_t
    robot.runPID()
    next_t = ticks_add(next_t, int(Delay / robot.scale))    # same rule everywhere
    if ticks_diff(next_t, ticks_us()) < 0:                   # overran its slot
        next_t = ticks_us()
    while ticks_diff(next_t, ticks_us()) > 0:
        pass
def tickturning():
    global next_t
    robot.turning()
    next_t = ticks_add(next_t, int(Delay / robot.scale))    # same rule everywhere
    if ticks_diff(next_t, ticks_us()) < 0:                   # overran its slot
        next_t = ticks_us()
    while ticks_diff(next_t, ticks_us()) > 0:
        pass

def run_steps(n):
    for _ in range(n):
        tick()

def run_stepstruning(n):
    for _ in range(n):
        tickturning()
try:
    while True:
        tick()
        if pid.readings[0] > 0.15 and pid.readings[6] > 0.15:
            robot.speed = 0.4
            run_steps(int(450))
            robot.speed = 0.8
            run_steps(int(4400))
            robot.speed = 0.8
            run_stepstruning(int(3050))
   
    
            
finally:
    robot._PID_Controller_stop()
    motor1.stop()
    motor2.stop()




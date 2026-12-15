from stepper_motor_faster import StepperMotor
from PID2 import PID
from machine import Pin
from time import sleep, ticks_diff, ticks_us, sleep_us, ticks_add
import _thread
import math

class DifferentialDrive:
    def __init__(self, motor1:StepperMotor, motor2:StepperMotor, deviance:PID,    wheelbase=238, wheel_dia=87, steps_per_rev=400,  pid_period_us=1000,  min_delay=500):
        self.motor1 = motor1
        self.motor2 = motor2
        self.deviance = deviance
        self.devianceDelay = 0        # shared value: written by core 1, read by core 0
        self.pid_running = False
        self.pid_period_us = pid_period_us   # how often the PID runs
        self.min_delay = min_delay
        self.py_curr_step = True
        self.speedkon = 0.5
        self.wheel_circ = wheel_dia * math.pi
        self.wheelbase_circ = wheelbase * math.pi
        self.steps_per_rev = steps_per_rev

        self.motor1_accumulator = 0
        self.motor2_accumulator = 0

        self.out = 0
        self.dev = 0

        self.scale = 1
   

    def _PIDorControllerinnit(self):

            self.pid_running = True
            _thread.start_new_thread(self._pid_loop, ())


    def _pid_loop(self):
        while self.pid_running:
            try:
                self.dev = self.deviance.deviance()
                self.out = self.deviance.PID_update(self.dev)
            except Exception as e:
                self.out = 0
                print("pid error:", e)
            sleep_us(self.pid_period_us)
            
    def _PID_Controller_stop(self):
        self.pid_running = False
        self.controllerDataLoop_running = False

    def ballsack(self):

        if self.motor1_accumulator >= 1.0:
            self.motor1_accumulator -= 1.0
            self.motor1.set_step()

        if self.motor2_accumulator >= 1.0:
            self.motor2_accumulator -= 1.0
            self.motor2.set_step()

    def runPID(self, max_pwm):
        out = self.out                  # read the shared value once
        a = abs(out)
        """
        min_scale = 0.5
        slope = 0.15
        slow_start = 0.3
        recover = 0.001                 # max scale regained per call

        # speed the current steering asks for
        target = max(min_scale, 1 - slope * max(a - slow_start, 0))

        # brake instantly, recover gradually
        if target < self.scale:
            self.scale = target
        else:
            self.scale = min(target, self.scale + recover)
        scale = self.scale
        """
        if a > 0.9:
            self.scale = max(self.scale-0.0008, 0.7)
        elif a < 0.6:
            self.scale = min(self.scale+0.0002, 1)

        turn = min(a, 1.0)*self.scale

        
        self.motor1_accumulator += self.scale
        self.motor2_accumulator += self.scale

        full = int(max_pwm) 
        reduced = int(max_pwm * max(1 - turn, 0))

        if out > 0:
            self.motor2_accumulator -= turn
            self.motor1.pwm_pct = full
            self.motor2.pwm_pct = reduced
        else:
            self.motor1_accumulator -= turn
            self.motor1.pwm_pct = reduced
            self.motor2.pwm_pct = full

        self.ballsack()

    def turn_in_place(self, angle, delay):
        """
        Rotates the motors in opposing directions to make the robot rotate a given angle.

        Args:
            angle (float): the angle in degrees to rotate the robot in place
            delay (float): the delay to drive the motors with 
        """
        arc = self.wheelbase_circ * abs(angle) / 360

        full_steps = arc / self.wheel_circ * self.steps_per_rev

        if angle >= 0:
            self._move(full_steps, delay, "backward", "forward")
        else:
            self._move(full_steps, delay, "forward", "backward")

    
    def _move(self, steps, delay, dirleft, dirright):
        for _ in range(steps):
            self.motor1.set_step(dirleft)
            self.motor2.set_step(dirright)
            sleep_us(delay)

    def drive_distance(self, distance_mm, delay):
        steps = self.steps_per_rev/self.wheel_circ * distance_mm
        self._move(steps, delay, "forward", "forward")
            
        
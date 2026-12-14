from stepper_motor import StepperMotor
from PID import PID
from machine import Pin
from time import sleep, ticks_diff, ticks_us, sleep_us, ticks_add
import math
import gc
import _thread

class DifferentialDrive:
    def __init__(self, motor1:StepperMotor, motor2:StepperMotor, deviance:PID, wheelbase, wheel_dia, steps_per_rev=200, pid_period_us=100000, pid_scale=2000, min_delay=2000):
        self.motor1 = motor1
        self.motor2 = motor2
        self.phase1 = 0
        self.phase2 = 0
        self.deviance = deviance
        self.devianceDelay = 0        # shared value: written by core 1, read by core 0
        self.pid_running = False
        self.pid_period_us = pid_period_us   # how often the PID runs
        self.min_delay = min_delay
        self.py_curr_step = True

        self.controllerDataLoop_running = True

        self.motor1_accumulator = 0
        self.motor2_accumulator = 0

        self.out = 0
        self.y = 0
        self.z = 0
        self.button = 0
        self.dev = 0
   

    def _PIDorControllerinnit(self, stepmode, microsteps=None):
            self.motor1.set_step_mode(stepmode, microsteps)
            self.motor2.set_step_mode(stepmode, microsteps)
            self.seq1 = self.motor1.modes[self.motor1.mode]
            self.seq2 = self.motor2.modes[self.motor2.mode]
            self.seqreverse = self.seq1.reverse()
            self.n = len(self.seq1)
            if len(self.seq2) != self.n:
                raise ValueError("both motors must use the same step mode")

            self.pid_running = True
            _thread.start_new_thread(self._pid_loop, ())


    def _pid_loop(self):                     # runs on core 1
        try:
            while self.pid_running:
                self.dev = self.deviance.deviance()
                self.out = self.deviance.PID_update(self.dev)
                sleep_us(self.pid_period_us)
        except Exception as e:
            print("pid thread died:", e)  
            
    def _PID_Controller_stop(self):
        self.pid_running = False
        self.controllerDataLoop_running = False

    def ballsack(self, seq1, n):

        if self.motor1_accumulator >= 1.0:
            self.motor1_accumulator -= 1.0
            self.phase1 = (self.phase1 + 1) % n
        elif self.motor1_accumulator <= -1.0:
            self.motor1_accumulator += 1.0
            self.phase1 = (self.phase1 - 1) % n

        if self.motor2_accumulator >= 1.0:
            self.motor2_accumulator -= 1.0
            self.phase2 = (self.phase2 + 1) % n
        elif self.motor2_accumulator <= -1.0:
            self.motor2_accumulator += 1.0
            self.phase2 = (self.phase2 - 1) % n

        self.motor1.set_step(seq1[self.phase1])
        self.motor2.set_step(seq1[self.phase2])

    def runPID(self, max_pwm):

        self.motor1_accumulator += 1
        self.motor2_accumulator += 1

        turn_fraction = max(abs(self.out), 0.20)

        if self.out > 0: 
            self.motor2_accumulator -= turn_fraction
            self.motor2.v = max_pwm * min(1-turn_fraction, 1)
        else:
            self.motor1_accumulator -= turn_fraction
            self.motor1.v = max_pwm * min(1-turn_fraction, 1)
    

    def full_step(step): #
        if step:
            pin1.toggle()
            pin3.toggle()
        else:
            pin0.toggle()
            pin2.toggle()
        
        return not step





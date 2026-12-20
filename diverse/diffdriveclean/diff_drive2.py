from stepper_motor_faster import StepperMotor
from PID2 import PID
from machine import Pin
from time import sleep, ticks_diff, ticks_us, sleep_us, ticks_add
import _thread

class DifferentialDrive:
    def __init__(self, motor1:StepperMotor, motor2:StepperMotor, deviance:PID, pid_period_us=100000, min_delay=2000):
        self.motor1 = motor1
        self.motor2 = motor2
        self.deviance = deviance
        self.devianceDelay = 0        # shared value: written by core 1, read by core 0
        self.pid_running = False
        self.pid_period_us = pid_period_us   # how often the PID runs
        self.min_delay = min_delay
        self.py_curr_step = True
        self.speed = 1.0

        self.s1 = 0.0          # current slow-down of wheel 1 (0 = full rate, 1 = stopped)
        self.s2 = 0.0
        self.relax = 0.002   



        self.motor1_accumulator = 0
        self.motor2_accumulator = 0

        self.out = 0
        self.dev = 0

        self.scale = 0.7

        self.steps_since_finish = 0
        self.time_since_start = 0
   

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

    def runPID(self):
        out = self.out                  # read the shared value once
        a = abs(out)

    
        
        self.scale = min(self.scale+0.00005, self.speed)
        turn = min(a, 1.0)#*self.scale
        
        self.motor1_accumulator += 1 #self.scale
        self.motor2_accumulator += 1 #self.scale

        if out > 0:
            self.motor2_accumulator -= turn
        else:
            self.motor1_accumulator -= turn

        self.ballsack()

    def turning(self):


        
            
            self.scale = min(self.scale+0.00005, self.speed)

            
            self.motor1_accumulator += 1 #self.scale
            self.motor2_accumulator += 1 #self.scale

            self.motor2_accumulator -= 0.2865


            self.ballsack()
    # def runPID(self, max_pwm):

    #     out = self.out
    #     a = abs(out)

    #     if a > 1.0:
    #         self.scale = min(self.scale, 0.7)          # slow down, never speed up
    #     else:
    #         self.scale = min(self.scale + 0.0004, 1)

    #     turn = min(a, 1.0) * self.scale

    #     full = int(max_pwm)
    #     reduced = int(max_pwm * max(1 - turn, 0.50))

    #     t1 = t2 = self.scale                           # wanted rate of each wheel
    #     if out > 0:
    #         t2 = self.scale - turn
    #         self.motor1.pwm_pct = full
    #         self.motor2.pwm_pct = reduced
    #     else:
    #         t1 = self.scale - turn
    #         self.motor1.pwm_pct = reduced
    #         self.motor2.pwm_pct = full

    #     # slow down at once, speed up gradually
    #     self.r1 = t1 if t1 < self.r1 else min(t1, self.r1 + self.up)
    #     self.r2 = t2 if t2 < self.r2 else min(t2, self.r2 + self.up)

    #     self.motor1_accumulator += self.r1
    #     self.motor2_accumulator += self.r2
    #     self.ballsack()




from PID import PID
from PIOStepper import StepperMotorPIO
import _thread as thread   
from time import sleep_us, sleep_ms


class DiffDrivePIO:
    def __init__(self, motor_left: StepperMotorPIO, motor_right: StepperMotorPIO, pid : PID, pid_period_us=1000, base_delay=0.0007):
        self.motor_left = motor_left
        self.motor_right = motor_right
        self.dev = 0
        self.out = 0
        self.pid = pid  
        self.pid_period_us = pid_period_us
        self.base_delay = base_delay
        self.motor_left_accumulator = 0
        self.motor_right_accumulator = 0

        self.pid_running = True
        thread.start_new_thread(self._pid_loop, ())

    def _pid_loop(self):                     # runs on core 1
        try:
            while self.pid_running:
                self.dev = self.pid.deviance()
                self.out = self.pid.PID_update(self.dev)
                sleep_us(self.pid_period_us)
        except Exception as e:
            print("pid thread died:", e)

    def start(self):
        self.motor_left.start_sm()
        self.motor_right.start_sm()

    def ballsack(self, seq1, n):

        if self.motor_left_accumulator >= 1.0:
            self.motor_left_accumulator -= 1.0
            self.phase1 = (self.phase1 + 1) % n
        elif self.motor_right_accumulator <= -1.0:
            self.motor_right_accumulator += 1.0
            self.phase1 = (self.phase1 - 1) % n

        if self.motor2_accumulator >= 1.0:
            self.motor2_accumulator -= 1.0
            self.phase2 = (self.phase2 + 1) % n
        elif self.motor2_accumulator <= -1.0:
            self.motor2_accumulator += 1.0
            self.phase2 = (self.phase2 - 1) % n

        self.motor_left.step()
        self.motor_right.step()

    def stop(self):
        self.pid_running = False
        self.motor_left.stop()
        self.motor_right.stop()


        

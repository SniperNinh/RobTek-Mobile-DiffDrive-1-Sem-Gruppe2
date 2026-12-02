from PID import PID
from PIOStepper import StepperMotorPIO
import _thread as thread   
from time import sleep_us


class DiffDrivePIO:
    def __init__(self, motor_left: StepperMotorPIO, motor_right: StepperMotorPIO, pid : PID, pid_period_us=1000, base_delay=0.0007):
        self.motor_left = motor_left
        self.motor_right = motor_right
        self.dev = 0
        self.out = 0
        self.pid = pid  
        self.pid_period_us = pid_period_us
        self.base_delay = base_delay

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
    
    
    def run(self):
        d = self.base_delay
        if self.out < 0:
            self.motor_right.update_delay(d * (1 - self.out))
            self.motor_left.update_delay(d)
        elif self.out > 0:
            self.motor_right.update_delay(d)
            self.motor_left.update_delay(d * (1 + self.out))
        else:
            self.motor_left.update_delay(d)
            self.motor_right.update_delay(d)

    def stop(self):
        self.pid_running = False
        self.motor_left.stop()
        self.motor_right.stop()


        

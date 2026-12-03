from DiffDrivePIO import DifferentialDrive
from PID import PID
import _thread
from machine import ADC
from time import sleep_us

class Robot:
    def __init__(self, motor_left_base, motor_left_pwm, motor_right_base, motor_right_pwm, pwm_freq, max_pwm_pct, min_delay):
        self.diff_drive = DifferentialDrive(
            motor_left_base=motor_left_base,
            motor_left_pwm=motor_left_pwm,
            motor_right_base=motor_right_base,
            motor_right_pwm=motor_right_pwm,
            pwm_freq=pwm_freq,
            max_pwm_pct=max_pwm_pct,
            min_delay=min_delay)

        self.driving = False
        
        self.pid = PID(kp = 7, ki = 0, kd = 0, target = 0, ldrmiddle=ADC(26), ldrright=ADC(28), ldrleft=ADC(27))

        self.pid_running = False
        self.dev = 0
        self.out = 0
        self.pid_period_us = 100_000
    
    def _pid_loop(self):                     # runs on core 1
        try:
            while self.pid_running:
                self.dev = self.pid.deviance()
                self.out = self.pid.PID_update(self.dev)
                sleep_us(self.pid_period_us)
        except Exception as e:
            print("pid thread died:", e)  

    def start_pid(self):
        self.pid_running = True
        _thread.start_new_thread(self._pid_loop, ())
    
    def stop_pid(self):
        self.pid_running = False

    def pid_turn_update(self):
        self.diff_drive.update_fraction_delays(self.out)

    def start_driving(self):
        self.driving = True
        self.start_pid()
        self.diff_drive.start_follow()
        while self.driving:
            self.pid_turn_update()
            print(self.out)

    def stop(self):
        self.stop_pid()
        self.diff_drive.stop()


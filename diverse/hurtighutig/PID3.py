from utime import sleep
import time
from multiplexer2 import MUX

class PID:
    def __init__(self, kp, ki, kd, target, mux: MUX):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.mux = mux
        self.last_check = time.ticks_ms()
        self.last_out = 0.0
        self.last_us = time.ticks_us()
        self.integral = 0.0
        self.previous_error = 0.0
        self.last_side = 1

        buffer = 150
        self.max_readin =  [i+buffer for i in [56349, 51356, 55501, 54845, 46235, 54989, 51676]]
        self.min_readin =  [i-buffer for i in [33192, 23317, 28438, 28214, 18532, 30503, 21189]]

        self.off_line_deviance_amount = 2.5
    
    def adjust_sensor_readings(self, readings): 
        adjusted = []

        for i, adc in enumerate(readings):
            new_val = (adc - (self.min_readin[i])) / ((self.max_readin[i])-(self.min_readin[i]))
            adjusted.append(1-max(0, min(new_val, 1)))

        return adjusted

    def deviance(self):
        raw = self.mux.get_sensor_output()
        readings = self.adjust_sensor_readings(raw)
        total = sum(readings)

        if total < 0.3:                      # no sensor sees the line (tune 0.2 to 0.5)
            return self.off_line_deviance_amount * self.last_side

        s1, s2, s3, s4, s5, s6, s7 = readings
        dev = (-3*s1 - 2*s2 - s3 + s5 + 2*s6 + 3*s7) / total
        if dev != 0:
            self.last_side = 1 if dev > 0 else -1
        return dev

    def PID_update(self, deviance):
        now = time.ticks_us()
        dt = time.ticks_diff(now, self.last_us) / 1000

        if dt <= 0:
            return self.last_out
        
        self.last_us = now

        error = self.target - deviance

        P = self.kp * error
        self.integral += error  * dt
        I = self.integral * self.ki
        dy = (error - self.previous_error) / dt
        D =  self.kd * dy

        out = P + I + D

        self.integral += error*dt
        self.previous_error = error

        self.last_out = out
        return out







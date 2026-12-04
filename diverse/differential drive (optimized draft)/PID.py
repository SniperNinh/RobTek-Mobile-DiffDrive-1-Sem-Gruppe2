from utime import sleep
import time
from Multiplexer import MUX

class PID:
    def __init__(self, kp, ki, kd, target, mux: MUX):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.mux = mux
        self.last_check = time.ticks_ms()
        self.last_out = 0.0
        self.last_us = 0
        self.integral = 0.0
        self.previous_error = 0.0
        
        self.last_deviance_on_line = 0.0
        self.threshold = 0.2
        self.off_line_deviance_amount = 3.0

        buffer = 50
        self.max_readin =  [i+buffer for i in [52972, 53933, 45755, 53357, 53997, 47003, 50060]]
        self.min_readin =  [i-buffer for i in [24517, 25126, 17412, 25702, 28759, 19620, 19332]]
    
    def adjust_sensor_readings(self, readings): 
        adjusted = []

        for i, adc in enumerate(readings):
            new_val = (adc - (self.min_readin[i])) / ((self.max_readin[i])-(self.min_readin[i]))
            adjusted.append(1-max(0, min(new_val, 1)))

        return adjusted

    def deviance(self):
        readings = self.adjust_sensor_readings(self.mux.get_sensor_output())
        s1, s2, s3, s4, s5, s6, s7 = readings
        total = sum(readings)

        if total < self.threshold:
            if self.last_deviance_on_line > 0:
                return self.off_line_deviance_amount
            else:
                return self.off_line_deviance_amount * -1
        
        if total > 0:
            deviance = (
                s1 * -3 +
                s2 * -2 +
                s3 * -1 +
                s4 * 0 +
                s5 * 1 +
                s6 * 2 +
                s7 * 3
            ) / total
        else:
            deviance = 0

        self.last_deviance_on_line = deviance
        return deviance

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







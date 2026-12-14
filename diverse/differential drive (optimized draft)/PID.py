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

        buffer = 150
        self.max_reading =  [i+buffer for i in [56349, 51356, 55501, 54845, 46235, 54989, 51676]]
        self.min_reading =  [i-buffer for i in [33192, 23317, 28438, 28214, 18532, 30503, 21189]]

        self.last_raw_readings_on_line = 0.0
        self.threshold = sum(self.min_reading)*1.1
        self.off_line_deviance_amount = 2.5
    
    def adjust_sensor_readings(self, readings): 
        adjusted = []

        for i, adc in enumerate(readings):
            new_val = (adc - (self.min_reading[i])) / ((self.max_reading[i])-(self.min_reading[i]))
            adjusted.append(1-max(0, min(new_val, 1)))

        return adjusted

    def deviance(self):
        readings_raw = self.mux.get_sensor_output()

        if sum(readings_raw) < self.threshold:
            if self.last_raw_readings_on_line[0] > self.last_raw_readings_on_line[6]:
                return self.off_line_deviance_amount
            else:
                return self.off_line_deviance_amount * -1
        else:
            readings = self.adjust_sensor_readings(readings_raw)
            self.last_raw_readings_on_line = readings_raw

        s1, s2, s3, s4, s5, s6, s7 = readings
        total = sum(readings)
    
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







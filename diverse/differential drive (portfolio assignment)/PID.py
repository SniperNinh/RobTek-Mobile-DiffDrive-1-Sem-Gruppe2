from machine import Pin
from machine import ADC
from utime import sleep
import time
from multiplexer import MUX

class PID:
    def __init__(self, kp, ki, kd, target, mux: MUX):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.last_check = time.ticks_ms()
        self.integral = 0.0
        self.previous_error = 0.0
        self.mux = mux
    
    def adjust_sensor_readings(self, readings):
        max_reading =  [52972, 53933, 45755, 53357, 53997, 47003, 50060]
        min_reading =  [24517, 25126, 17412, 25702, 28759, 19620, 19332]
        
        buffer = 50

        adjusted = []

        for i, adc in enumerate(readings):
            new_val = (adc - (min_reading[i]-buffer)) / ((max_reading[i]+buffer)-(min_reading[i]-buffer))
            adjusted.append(max(0, min(new_val, 1)))

        return adjusted

    def deviance(self):
        readings = self.adjust_sensor_readings(self.mux.get_sensor_output())
        s1, s2, s3, s4, s5, s6, s7 = readings
        total = sum(readings)
        #print(readings)
        
        if total > 0:
            deviance = (
                s1 * 3 +
                s2 * 2 +
                s3 * 1 +
                s4 * 0 +
                s5 * -1 +
                s6 * -2 +
                s7 * -3
            ) / total
        else:
            deviance = 0

        print(deviance)
        return deviance

    def PID_update(self, deviance):
        now = time.ticks_ms()
        dt = now - self.last_check
        self.last_check = now
        if dt <= 0:
            return 0

        error = self.target - deviance
        
        P = self.kp * error
        self.integral += error  * dt
        I = self.integral * self.ki
        dy = (error - self.previous_error) / dt
        D =  self.kd * dy

        self.previous_error = error

        return P+I+D







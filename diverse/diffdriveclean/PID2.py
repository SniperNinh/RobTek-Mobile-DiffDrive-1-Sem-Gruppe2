from machine import Pin, ADC
import time
from multiplexer import MUX

class PID:
    def __init__(self, kp, ki, kd, target, mux: MUX):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.mux = mux

        self.last_check = time.ticks_us()   # was ticks_ms: must match the ticks_us used below
        self.integral = 0.0
        self.previous_error = 0.0
        self.d_filt = 0.0
        self.last_out = 0.0
        self.last_dev = 0.0

        buffer = 500
        self.max_readin = [i+buffer for i in [54605, 56413, 47291, 56477, 56525, 47979, 55757]]
        self.min_readin = [i-buffer for i in [17636, 30087, 16980, 27302, 27366, 21397, 26374]]

        self.readings = [0]*7

    def get_readings(self):
        return self.readings

    def adjust_sensor_readings(self, readings):
        adjusted = []
        for i, adc in enumerate(readings):
            new_val = (adc - self.min_readin[i]) / (self.max_readin[i] - self.min_readin[i])
            adjusted.append(1 - max(0, min(new_val, 1)))
        return adjusted

    def deviance(self):
        self.readings = self.adjust_sensor_readings(self.mux.get_sensor_output())
        total = sum(self.readings)

        #print(self.readings)
        #print(total)

        if total > 0.6:
            s1, s2, s3, s4, s5, s6, s7 = self.readings
            dev = (s1*-3 + s2*-2 + s3*-1 + s5*1 + s6*2 + s7*3) / total
            self.last_dev = dev
            return dev
        if self.last_dev > 0:       # line lost: keep turning the way it was last seen
            return 3.5
        if self.last_dev < 0:
            return -3.5
        return 0

    def PID_update(self, deviance):
        now = time.ticks_us()
        dt = time.ticks_diff(now, self.last_check) / 1000   # ms
        if dt <= 0:
            return self.last_out
        self.last_check = now

        error = self.target - deviance
        P = self.kp * error
        self.integral += error * dt
        I = self.ki * self.integral
        dy = (error - self.previous_error) / dt
        self.d_filt += 0.1 * (dy - self.d_filt)
        D = max(-1.0, min(1.0, self.kd * self.d_filt))
        self.previous_error = error

        self.last_out = P + I + D
        return self.last_out
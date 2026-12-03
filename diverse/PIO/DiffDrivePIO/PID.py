from machine import Pin
from machine import ADC
from utime import sleep
import time


class PID:
    def __init__(self, kp, ki, kd, target, ldrleft, ldrmiddle, ldrright):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.last_check = time.ticks_ms()
        self.integral = 0.0
        self.previous_error = 0.0
        self.left_sensor = ldrleft
        self.right_sensor = ldrright
        self.center_sensor = ldrmiddle

        self.left_sensor_max = 900
        self.left_sensor_min = 465

        self.center_sensor_max = 895
        self.center_sensor_min = 500

        self.right_sensor_max = 800
        self.right_sensor_min = 330

    def get_sensor_output(self, sensor):
        return sensor.read_u16() >> 6

    def normalize_sensor_output(self, left, center, right):
        left_norm = (left - self.left_sensor_min) / (self.left_sensor_max-self.left_sensor_min)
        center_norm = (center - self.center_sensor_min) / (self.center_sensor_max-self.center_sensor_min)
        right_norm = (right - self.right_sensor_min) / (self.right_sensor_max-self.right_sensor_min)

        left_norm = max(0, min(left_norm, 1))
        center_norm = max(0, min(center_norm, 1))
        right_norm = max(0, min(right_norm, 1))

        return left_norm, center_norm, right_norm
        
    
    def deviance(self):

        l = self.get_sensor_output(self.left_sensor)
        c = self.get_sensor_output(self.center_sensor)
        r = self.get_sensor_output(self.right_sensor)

        left_weight, center_weight, right_weight = self.normalize_sensor_output(
            self.get_sensor_output(self.left_sensor),
            self.get_sensor_output(self.center_sensor),
            self.get_sensor_output(self.right_sensor)
        )

        #print(f"left = {l} ({left_weight}), center = {c} ({center_weight}), right = {r} ({right_weight})")

        #print(f"left: {left_weight}, center: {center_weight}, right: {right_weight}")

        total = left_weight + center_weight + right_weight

        if total > 0:
            deviance = (
                left_weight * 1 +
                center_weight * 0 +
                right_weight * -1 
            ) / total
        else:
            deviance = 0

        #print(deviance)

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







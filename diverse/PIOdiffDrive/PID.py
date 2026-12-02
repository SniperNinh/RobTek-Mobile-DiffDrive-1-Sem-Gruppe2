from machine import Pin
from machine import ADC
from utime import sleep
import time

class PID:
    def __init__(self, kp, ki, kd, target, ldrleft, ldrmiddle, ldrright ):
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

    def get_sensor_output(self, sensor):
        return sensor.read_u16() >> 6
    def adjust_sensor_readings(self, left_weight, center_weight, right_weight):
        left_max, left_min = 880, 515
        center_max, center_min = 875, 465
        right_max, right_min = 760, 300

        # Adjust the readings to a scale of 0 to 1
        left_weight = (left_weight - left_min) / (left_max - left_min)
        center_weight = (center_weight - center_min) / (center_max - center_min)
        right_weight = (right_weight - right_min) / (right_max - right_min)

        # Clamp the values between 0 and 1
        self.left_weight = max(0, min(1, left_weight))
        self.center_weight = max(0, min(1, center_weight))
        self.right_weight = max(0, min(1, right_weight))

    
    def deviance(self):

        left_weight = self.get_sensor_output(self.left_sensor)
        center_weight = self.get_sensor_output(self.center_sensor)
        right_weight = self.get_sensor_output(self.right_sensor)

        self.adjust_sensor_readings(left_weight, center_weight, right_weight)
        total = self.left_weight + self.center_weight + self.right_weight
        
        if total > 0:
            deviance = (
                self.left_weight * 1 +
                self.center_weight * 0 +
                self.right_weight * -1 
            ) / total
        else:
            deviance = 0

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







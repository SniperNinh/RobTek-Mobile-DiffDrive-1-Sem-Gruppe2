import time

class PID:
    def __init__(self, kp, ki, kd, target):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.target = target
        self.last_check = time.time()/1000
        
        self.integral = 0.0
        self.previous_error = 0.0

    def PID_update(self, deviance):
        now = time.time()/1000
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


    def deviance(self, sensor1, sensor2, sensor3):
        left_weight = sensor1
        center_weight = sensor2
        right_weight = sensor3

        total = left_weight + center_weight + right_weight

        if total > 0:
            deviance = (
                left_weight * -1 +
                center_weight * 0 +
                right_weight * 1 
            ) / total
        else:
            deviance = 0

        return deviance
"""
while True:
    position = 0- deviance()
    correction = pid.PID_update(deviance())
    print(correction, deviance())
    sleep(0.1)
"""
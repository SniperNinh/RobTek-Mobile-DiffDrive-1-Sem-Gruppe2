
class DifferentialDrive:
    def __init__(self, stepper_left, stepper_right, base_delay):
        self.left_motor = stepper_left
        self.right_motor = stepper_right
        self.base_delay = base_delay
    
    def update_motors(self, speed, rotation):
        if speed != 0:
            self.left_motor.start_sm() #make sure the motors are on
            self.right_motor.start_sm()
            if rotation < 0:
                self.right_motor.update_delay(self.base_delay * (1 - rotation*2) /speed)
                self.left_motor.update_delay(self.base_delay/speed)
            elif rotation > 0:
                self.right_motor.update_delay(self.base_delay/speed)
                self.left_motor.update_delay(self.base_delay * (1 + rotation*2) /speed)
            else:
                self.left_motor.update_delay(self.base_delay/speed)
                self.right_motor.update_delay(self.base_delay/speed)

        else:
            self.stop()

    def stop(self):
        self.left_motor.stop()
        self.right_motor.stop()

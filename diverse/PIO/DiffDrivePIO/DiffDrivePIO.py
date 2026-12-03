from stepper_motor_halfstep_PIO import StepperMotorPIO


class DifferentialDrive:
    def __init__(self, motor_left_base, motor_left_pwm, motor_right_base, motor_right_pwm, pwm_freq, max_pwm_pct, min_delay):
        self.motor_left = StepperMotorPIO(sm_id=0, base_pin=motor_left_base, pwm_pin=motor_left_pwm, pwm_freq=pwm_freq, pwm_pct=max_pwm_pct)
        self.motor_right = StepperMotorPIO(sm_id=1, base_pin=motor_right_base, pwm_pin=motor_right_pwm, pwm_freq=pwm_freq, pwm_pct=max_pwm_pct)
        self.pwm_freq = pwm_freq
        self.max_pwm_pct = max_pwm_pct
        self.min_delay = min_delay
    
    def update_fraction_delays(self, turn_fraction):
        # function for updating the two stepper motors delays to match the turn fraction
        # turn delays
        # turn direction
        # ramp up

        if turn_fraction < 0: #left
            self.motor_left.update_delay(abs(self.min_delay / (1-turn_fraction)))
            self.motor_right.update_delay(self.min_delay)
        elif turn_fraction > 0:
            self.motor_left.update_delay(self.min_delay)
            self.motor_right.update_delay(abs(self.min_delay / (1-turn_fraction)))
        else:
            self.motor_left.update_delay(self.min_delay)
            self.motor_right.update_delay(self.min_delay)

    def start_follow(self):
        self.motor_left.start_sm()
        self.motor_right.start_sm()
    
    def stop(self):
        self.motor_left.stop()
        self.motor_right.stop()
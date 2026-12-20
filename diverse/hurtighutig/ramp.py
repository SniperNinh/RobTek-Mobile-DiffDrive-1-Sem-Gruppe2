from time import ticks_us, ticks_add, ticks_diff
from stepper_motor_faster2 import StepperMotor

class Ramp(StepperMotor):
    def __init__(self, pins,deccel=1000, accel=500, start_rate=500, **kwargs):
        super().__init__(pins, **kwargs)
        self.accel = accel            # how fast the speed may change (steps/s per second)
        self.rate = start_rate        # current speed in steps/s
        self.target = start_rate      # speed we want
        self.next_t = ticks_us()   
        self.deccel = deccel   # when the next step is due
        self.target = float(start_rate)

    def service(self):
        now = ticks_us()
        if ticks_diff(now, self.next_t) < 0:
            return                                    # not time for a step yet

        self.set_step()                               # your own step function

        if self.rate < self.target:                   # speed up a little
            self.rate = min(self.target, self.rate + self.accel / self.rate)
        elif self.rate > self.target:                 # slow down a little
            self.rate = max(self.target, self.rate - self.deccel / self.rate)

        self.next_t = ticks_add(now, int(1_000_000 / self.rate))

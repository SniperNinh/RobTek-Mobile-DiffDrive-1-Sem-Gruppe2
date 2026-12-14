import math
from machine import Pin, PWM
from time import sleep

class StepperMotor:
    def __init__(self, pins, pwm_pct=0.5, frequency=18_000):
        self.total_steps = 0 # counter til at vise hvor mange steps er forekommet
        self.outputs = [PWM(Pin(p, Pin.OUT)) for p in pins] # laver min pwm pin outputs   
        for o in self.outputs: #sætter frekvensen på mine pins
            o.freq(frequency)
        
        self.current_step = 0

        self.pwm_pct = int(pwm_pct * (2**16)) # sætter dutycycle
        
        self.stop() # starter med alle outputs slukket

    def start_step(self):
        full_step_mode = [
            [self.pwm_pct, self.pwm_pct, 0, 0],
            [0, self.pwm_pct, self.pwm_pct, 0],
            [0, 0, self.pwm_pct, self.pwm_pct],
            [self.pwm_pct, 0, 0, self.pwm_pct]
        ]
        for output, duty in zip(self.outputs, full_step_mode[self.current_step]): # sender en tilstand ud til de 4 pins
            output.duty_u16(duty)

    def set_step(self):
        if self.current_step == 0:
            self.outputs[3].duty_u16(0)
            self.outputs[1].duty_u16(self.pwm_pct)
        elif self.current_step == 1:
            self.outputs[0].duty_u16(0)
            self.outputs[3].duty_u16(self.pwm_pct)
        elif self.current_step == 2:
            self.outputs[1].duty_u16(0)
            self.outputs[3].duty_u16(self.pwm_pct)
        elif self.current_step == 3:
            self.outputs[2].duty_u16(0)
            self.outputs[0].duty_u16(self.pwm_pct)

    def stop(self):
        for output in self.outputs:
            output.duty_u16(0)


from time import ticks_us

stepp = StepperMotor([0, 1, 2, 3], pwm_pct=0.2, frequency=22_000)

stepp.start_step()
while True:
    tickie = ticks_us()
    stepp.set_step()
    print(ticks_us() - tickie)
    sleep(0.2)

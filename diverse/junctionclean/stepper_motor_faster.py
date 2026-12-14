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

        self.pwm_pct = int(pwm_pct * (2**16-1)) # sætter dutycycle
        
        self.stop() # starter med alle outputs slukket

    def start_step(self):
        half = [
            [self.pwm_pct, 0, 0, 0],
            [self.pwm_pct * 0.7071, self.pwm_pct * 0.7071, 0, 0],
            [0, self.pwm_pct, 0, 0],
            [0, self.pwm_pct * 0.7071, self.pwm_pct * 0.7071, 0],
            [0, 0, self.pwm_pct, 0],
            [0, 0, self.pwm_pct * 0.7071, self.pwm_pct * 0.7071],
            [0, 0, 0, self.pwm_pct],
            [self.pwm_pct * 0.7071, 0, 0, self.pwm_pct * 0.7071]
        ]
        for output, duty in zip(self.outputs, half[self.current_step]): # sender en tilstand ud til de 4 pins
            output.duty_u16(duty)

    def set_step(self, dir = "forward"):
        if self.current_step == 0:
            self.outputs[0].duty_u16(0)                       # 1100 -> 0100
        elif self.current_step == 1:
            self.outputs[2].duty_u16(self.pwm_pct)            # 0100 -> 0110
        elif self.current_step == 2:
            self.outputs[1].duty_u16(0)                       # 0110 -> 0010
        elif self.current_step == 3:
            self.outputs[3].duty_u16(self.pwm_pct)            # 0010 -> 0011
        elif self.current_step == 4:
            self.outputs[2].duty_u16(0)                       # 0011 -> 0001
        elif self.current_step == 5:
            self.outputs[0].duty_u16(self.pwm_pct)            # 0001 -> 1001
        elif self.current_step == 6:
            self.outputs[3].duty_u16(0)                       # 1001 -> 1000
        elif self.current_step == 7:
            self.outputs[1].duty_u16(self.pwm_pct)            # 1000 -> 1100
        if dir == "forward":
            self.current_step = (self.current_step + 1) % 8
        else:  
            self.current_step = (self.current_step - 1) % 8

    def stop(self):
        for output in self.outputs:
            output.duty_u16(0)


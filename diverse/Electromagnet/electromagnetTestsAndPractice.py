from machine import Pin, PWM
import time



class Electromagnet:
    
    def __init__(self, pin_number, freq):
        self.pin = PWM(Pin("GP5", Pin.OUT))
        self.pin.freq(freq)
       
        self.is_on = False
       
       

    def turn_on(self, pwm_pct):
        self.pin.duty_u16(int((1 << 16) * pwm_pct))
        self.is_on = True


    def turn_off(self):
        self.pin.duty_u16(0)
        self.is_on = False

    def toggle(self):
        if self.is_on:
            self.turn_off()
        else:
            self.turn_on(pwm_pct=0.2)  # Turn on with power (20% duty cycle)

    def is_active(self):
        return self.is_on

    def firstPulse(self):
        self.turn_on(1)
        time.sleep(0.2)
        self.turn_off()






from machine import Pin, PWM
from rp2 import PIO, StateMachine, asm_pio
from time import ticks_us, ticks_diff
import math
import gc
# start i python hvis man lige vil forstå hvad der foregår


# in our program we use the isr (input-shift-register) to store our pwm_repeats value
# and we use the osr (output-shift-register) to store our pwm_delay value
# we then move the values into the y and x registers to work as countdowns

"""
each step essentially works like this;

y = isr
while y != 0:
    x = osr
    set(pins, 0b1100)
    while x != 0:
        x -= 1
    set(pins, 0b0000)
    y -= 1
"""

# This value is hardcoded, its equal to pwm_high + pwm_low + 3
# If this value is off the calculated frequencies by the class cant be trusted
clock_cycles_per_PWM = 40

# by defining 'set_init' to a tupple with 4 entries we tell the 
# statemachine running the program that we are working with 4 pins
@asm_pio(set_init=(PIO.OUT_LOW, PIO.OUT_LOW, PIO.OUT_LOW, PIO.OUT_LOW))
def PIO_set_step():

    pwm_high = 7
    pwm_low = 30

    mov(y, isr)   # we are copying the pwm_repeats value in the isr into the y-register
    wrap_target() # when the program hits 'wrap()' it returns here without using a cycle, kinda like a 'while True'

    label("step_0")
    set(pins, 0b1100) [pwm_high]
    set(pins, 0b0000) [pwm_low]
    jmp(y_dec, "step_0")    # if y != 0, go run the code after the 'label("step_0")' and decrement y (after checking its value)
    mov(y, isr)
    jmp(not_x, "step_3")

    label("step_1")
    set(pins, 0b0110) [pwm_high]
    set(pins, 0b0000) [pwm_low]
    jmp(y_dec, "step_1")
    mov(y, isr)
    jmp(not_x, "step_0")

    label("step_2")
    set(pins, 0b0011) [pwm_high]
    set(pins, 0b0000) [pwm_low]
    jmp(y_dec, "step_2")
    mov(y, isr)
    jmp(not_x, "step_1")

    label("step_3")
    set(pins, 0b1001) [pwm_high]
    set(pins, 0b0000) [pwm_low]
    jmp(y_dec, "step_3")
    mov(y, isr)
    jmp(not_x, "step_2")

    wrap()




class StepperMotorPIO:
    def __init__(self, sm_id, base_pin, pwm_in, pwm_out, delay=0.001, pwm_freq=22_000, pwm_pct=0.2):
        """
        sm_id    ; the id of the statemachine to use, 0-3 & 4-7 are avaliable
        base_pin ; is the first GPIO pin for the output to the steppermotor, will define the base_pin + the next 3 pins
        pwm_in   ; the GPIO pin the statemachine follows for timing the step sequence
        pwm_out  ; the GPIO pin the stepper motor object defines as output for its pwm
        (pwm_in and pwm_out needs to be connected with a wire in hardware)
        delay    ; the default delay defined in the beginning
        pwm_freq ; the targeted frequency of the pwm
        pwm_pct  ; the default pwm duty cycle defined in the beginning
        """
        self._sm_direction = "forward"
        self._sm = StateMachine(sm_id, PIO_set_step, in_base=Pin(pwm_in), sideset_base=Pin(base_pin))
        self.sm_active = 0
        self.pio = PIO(0) #carefull using sm 4-7 if you are also using the wifi module

        self.pwm = PWM(Pin(pwm_out))
        self.pwm_freq = pwm_freq
        self.pwm.freq(pwm_freq)
        self.pwm.duty_u16(int(pwm_pct * (2**16 - 1)))
        self.step_repeats = 0
        self.update_delay(delay)
    
    def start_sm(self):
        self._sm.active(1)
        self.sm_active = 1

    def _change_direction(self, direction):
        if self._sm_direction == direction: return
        print("changing directionen")
        self._sm.active(0)
        self.pio.remove_program()
        if direction == "forward":
            self.pio.add_program(PIO_set_step)
        if direction == "backward":
            self.pio.add_program(PIO_reverse_set_step)
        self._sm_direction = direction
        self._sm.active(self.sm_active)

    def update_delay(self, new_delay):
        """
        Math for calculating precise delays
        floor(target_pwm_freq * new_delay) = step_repeats
        step_repeats/new_delay = actual_pwm_freq
        """
        #print(new_delay, int(new_delay * self.pwm_freq))
        if new_delay > 0 and self._sm_direction == "backward":
            self._change_direction("forward")
        if new_delay < 0 and self._sm_direction == "forward":
            self._change_direction("backward")
        step_repeats = int(abs(new_delay) * self.pwm_freq)
        if self.step_repeats == step_repeats: return
        self._sm.put(int(abs(new_delay) * self.pwm_freq))
        self._sm.exec("pull()")
        self.step_repeats = step_repeats
        print(int(abs(new_delay * self.pwm_freq)))
    
    def stop(self):
        self._sm.active(0)
        self.sm_active = 0
        self._sm.exec("nop() .side(0b0000)")

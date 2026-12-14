from machine import Pin, PWM
from rp2 import PIO, StateMachine, asm_pio, asm_pio_encode
from time import sleep, ticks_us
import gc

@asm_pio(set_init=(PIO.IN_HIGH), sideset_init=(PIO.OUT_LOW, PIO.OUT_LOW, PIO.OUT_LOW, PIO.OUT_LOW))
def PIO_full_step():
    """
    PIO assembly code for stepping through a full-step sequence.
    It synchronises with the 'in_base' input pin,
    where it follows the high-low timing.
    (as in, its step goes high when input is high, and output low when input is low)

    It repeats a step the amount of times stored in the OSR
    """
    wrap_target()
    label("step_0")
    wait(0, pin, 0) .side(0b1100)
    wait(1, pin, 0) .side(0b0000)
    jmp("step_0")

    label("step_1")
    wait(0, pin, 0).side(0b0110)
    wait(1, pin, 0).side(0b0000)
    jmp("step_1")

    label("step_2")
    wait(0, pin, 0).side(0b0011)
    wait(1, pin, 0).side(0b0000)
    jmp("step_2")

    label("step_3")
    wait(0, pin, 0).side(0b1001)
    wait(1, pin, 0).side(0b0000)
    jmp("step_3")
    
    wrap()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()
    nop()



class StepperMotorPIO:
    def __init__(self, sm_id, base_pin, pwm_pin, delay=0.001, pwm_freq=22_000, pwm_pct=0.3):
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
        self._sm = StateMachine(sm_id, PIO_full_step, in_base=Pin(pwm_pin), sideset_base=Pin(base_pin))
        self.current_step = 0 #-1 means stopped, 0-3 is the steps in the sequence

        self.pwm = PWM(Pin(pwm_pin))
        self.pwm_freq = pwm_freq
        self.pwm.freq(pwm_freq)
        self.pwm.duty_u16(int(pwm_pct * (2**16 - 1)))


        # pre-encoded jmp instructions.
        # instr : 0b000ssssscccaaaaa
        # where s*5 is five bits for sidesetting
        # c*3 is for choosing jmp condition
        # a*5 is the adress
        # we want 0 sidesetting, no condition and adress 1 | 4 | 7 | 10

        self.pio_step_encodes = (
            0b000_00000_000_00001,
            0b000_00000_000_00100,
            0b000_00000_000_00111,
            0b000_00000_000_01010
        )
    
    def start_sm(self):
        self._sm.active(1)

    def set_step(self, step):
        """
        step = 1, means one forward (wraps around)
        step = -1, means backwards, (wraps around)
        """
        
        self.current_step = (self.current_step + step) % 4
        self._sm.exec(self.pio_step_encodes[self.current_step])
        
    
    def stop(self):
        self._sm.active(0)
        self._sm.exec('nop().side(0b0000)')


"""
pin0 = Pin(0, Pin.OUT)
pin1 = Pin(1, Pin.OUT)
pin2 = Pin(2, Pin.OUT)
pin3 = Pin(3, Pin.OUT)

py_curr_step = True # true = even (0 is even)

def full_step(step): #
    if step:
        pin1.toggle()
        pin3.toggle()
    else:
        pin0.toggle()
        pin2.toggle()
    
    return not step


pin0.on()
pin1.on()
while True:
    tickie = ticks_us()
    py_curr_step = full_step(py_curr_step)
    print(ticks_us() - tickie)
    sleep(0.2)
try:
    pass
except BaseException as e:
    print(e)
    pin0.off()
    pin1.off()
    pin2.off()
    pin3.off()
"""


stepp = StepperMotorPIO(sm_id=0, base_pin=4, pwm_pin=17)

stepp.start_sm()

try:
    for _ in range(1000):
        tickie = ticks_us()
        stepp.set_step(1)
        print(ticks_us() -tickie)
        sleep(0.002)
    for _ in range(1250):
        gc.collect()
        tickie = ticks_us()
        stepp.set_step(1)
        print(ticks_us() -tickie)
        sleep(0.00175)
    for _ in range(1500):
        gc.collect()
        tickie = ticks_us()
        stepp.set_step(1)
        print(ticks_us() -tickie)
        sleep(0.0015)
    for _ in range(2000):
        tickie = ticks_us()
        gc.collect()
        stepp.set_step(1)
        print(ticks_us() -tickie)
        sleep(0.001)

except BaseException as e:
    stepp.stop()


from machine import Pin, PWM
from rp2 import PIO, StateMachine, asm_pio



@asm_pio(sideset_init=(PIO.OUT_LOW,) * 4, set_init=(PIO.OUT_LOW,) * 4)
def coil_fwd():
    pull()                          # initial periods-per-step - 1
    mov(x, osr)                     # x holds the config between refreshes

    wrap_target()

    pull(noblock)                   # new value if queued, else OSR = x
    mov(x, osr)                     # remember it

    mov(y, osr)
    label("step_0")
    wait(0, pin, 0).side(0b1100)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_0")

    mov(y, osr)
    label("step_1")
    wait(0, pin, 0).side(0b0110)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_1")

    mov(y, osr)
    label("step_2")
    wait(0, pin, 0).side(0b0011)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_2")

    mov(y, osr)
    label("step_3")
    wait(0, pin, 0).side(0b1001)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_3")

    wrap()


@asm_pio(sideset_init=(PIO.OUT_LOW,) * 4, set_init=(PIO.OUT_LOW,) * 4)
def coil_rev():
    pull()
    mov(x, osr)

    wrap_target()

    pull(noblock)
    mov(x, osr)

    mov(y, osr)
    label("step_0")
    wait(0, pin, 0).side(0b1001)    # same patterns, reverse order
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_0")

    mov(y, osr)
    label("step_1")
    wait(0, pin, 0).side(0b0011)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_1")

    mov(y, osr)
    label("step_2")
    wait(0, pin, 0).side(0b0110)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_2")

    mov(y, osr)
    label("step_3")
    wait(0, pin, 0).side(0b1100)
    wait(1, pin, 0).side(0b0000)
    jmp(y_dec, "step_3")

    wrap()

class StepperMotorPIO:

    def __init__(self, sm_id, base_pin, pwm_pin, delay=0.002, pwm_freq=22_000, pwm_pct=0.2):
        self._sm_id = sm_id
        self._base_pin = base_pin
        self._pwm_pin = pwm_pin
        self._running = False        
        self._reverse = False   
        self._sm = None
        self.step_repeats = 0

        self.pwm_freq = pwm_freq
        self.pwm = PWM(Pin(pwm_pin))        
        self.pwm.freq(pwm_freq)
        self.set_duty(pwm_pct)
        self.update_delay(delay)



    def set_duty(self, pct):
        self.pwm.duty_u16(int(pct * (2**16 - 1)))

    def _build_sm(self):
        if self._sm is not None:
            self._sm.active(0)
        self._sm = StateMachine(self._sm_id, coil_rev if self._reverse else coil_fwd, freq=2_000_000, sideset_base=Pin(self._base_pin), set_base=Pin(self._base_pin), in_base=Pin(self._pwm_pin))
        
    def change_direction(self, direction):
        """direction is "forward" or "backward"."""
        reverse = (direction == "backward")
        if reverse == self._reverse:
            return                           
        self._reverse = reverse
        if self._running:
            self.start_sm()                  

    def update_delay(self, delay):
        """Positive = forward, negative = backward."""
        if delay < 0:
            self.change_direction("backward")
        elif delay > 0:
            self.change_direction("forward")
        # delay == 0 keeps the current direction

        self.step_repeats = max(0, round(abs(delay) * self.pwm_freq) - 1)
        
        if self._running and self._sm is not None and self._sm.tx_fifo() == 0:
            self._sm.put(self.step_repeats)

    def start_sm(self):
        self._build_sm()
        self._sm.put(self.step_repeats)      # satisfies the initial pull()
        self._sm.active(1)
        self._running = True

    def stop(self):
        if self._sm is not None:
            self._sm.active(0)
            self._sm.exec("set(pins, 0)")    # coils off
        self._running = False
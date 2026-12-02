from machine import Pin, PWM
from rp2 import PIO, StateMachine, asm_pio
from time import sleep


@asm_pio(set_init=(PIO.OUT_LOW))
def PIO_IRQ_thingie():
    wrap_target()
    wait(1, irq, 0)
    set(pins, 0b0)
    wait(1, irq, 1)
    set(pins, 0b1)
    wrap()

@asm_pio(set_init=(PIO.OUT_LOW))
def PIO_IRQ_raiser():
    wrap_target()
    nop() [31]
    irq(0)
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    nop() [31]
    irq(1)
    wrap()



sm = StateMachine(1, PIO_IRQ_thingie, set_base=Pin(17, Pin.OUT))
sm2 = StateMachine(0, PIO_IRQ_raiser, freq=2000)

sm2.irq(lambda pio: print(bin(sm2.irq().flags())))



try:
    sm.active(1)
    sm2.active(1)
    while True:
        pass
except:
    sm.active(0)
    sm2.active(0)

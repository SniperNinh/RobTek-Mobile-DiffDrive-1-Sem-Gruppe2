from machine import Pin
from time import sleep


pin1 = Pin(20, Pin.OUT)
pin2 = Pin(21, Pin.OUT)

pin1.off()
pin2.off()


sleep(1)


pin1.toggle()

sleep(1)

pin1.toggle()
pin2.toggle()

sleep(1)

pin1.toggle()


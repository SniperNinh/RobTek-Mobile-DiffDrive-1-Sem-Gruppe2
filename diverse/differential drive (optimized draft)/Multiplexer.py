from machine import ADC
from machine import Pin
from time import sleep, ticks_ms

class MUX:
    def __init__(self, add_pin_1, add_pin_2, add_pin_3, adc_pin):
        self.address_pins = (
            Pin(add_pin_1, Pin.OUT),
            Pin(add_pin_2, Pin.OUT),
            Pin(add_pin_3, Pin.OUT)
        )

        self.addresses = (
            (0, 0, 0), # 1
            (0, 0, 1), # 2
            (0, 1, 0), # 3
            (1, 0, 0), # 4
            (1, 1, 0), # 5
            (0, 1, 1), # 6
            (1, 0, 1), # 7
        )

        self.adc = ADC(adc_pin)

    def read_adc(self):
        return self.adc.read_u16()

    def set_address(self, s1, s2, s3):
        self.address_pins[0].value(s1)
        self.address_pins[1].value(s2)
        self.address_pins[2].value(s3)

    def get_sensor_output(self):
        out = [0]*len(self.addresses)
        for i, add in enumerate(self.addresses):
            self.set_address(add[0], add[1], add[2])
            #sleep(0.001)
            out[i] = self.read_adc()
        return out

#mp = MUX(22, 19, 18, 28)

#while True:
#    sleep(0.1)
#    print(mp.get_sensor_output())
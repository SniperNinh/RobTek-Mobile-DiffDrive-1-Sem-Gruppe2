from stepper_motor_halfstep_PIO import StepperMotorPIO
from diff_drive import DifferentialDrive
from WiFiHandler import WifiHandler
from time import sleep
from machine import Pin
from LCD import *


Pin("LED").off()

wifieee = WifiHandler("Redmi 9", "mr meowa", "10.230.172.167")

Pin("LED").on()

PIO_stepperleft = StepperMotorPIO(sm_id=0, base_pin=0, pwm_pin=16, pwm_pct=0.3)
PIO_stepperright = StepperMotorPIO(sm_id=1, base_pin=4, pwm_pin=18, pwm_pct=0.3)

diff_driving = DifferentialDrive(PIO_stepperleft, PIO_stepperright, base_delay=0.0007)

switch = Pin(15, Pin.IN, Pin.PULL_DOWN)


try:

    while True:
        y_val, z_val, buttons = wifieee.get_data()

        if (buttons & 0b10 != 0) or switch.value() == 1:
            raise BaseException("emergency stop")

        if buttons & 0b01 == 0:
            PIO_stepperleft.stop()
            PIO_stepperright.stop()
            show(0)
            continue
        
        rotation = max(-100, min(100, y_val))/100
        # Deadzone
        if abs(rotation) < 0.2:
            rotation = 0
        
        speed = max(-100, min(100, z_val))/100
        # Deadzone
        if abs(speed) < 0.2:
            speed = 0
        
        show(speed*100)
        
        diff_drive.update_motors(speed=speed, rotation=rotation)

except BaseException as e:
    print(e)
    PIO_stepperleft.stop()
    PIO_stepperright.stop()
    wifieee.delete()
    Pin("LED").off()

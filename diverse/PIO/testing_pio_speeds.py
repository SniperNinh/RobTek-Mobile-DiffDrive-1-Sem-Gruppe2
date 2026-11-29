from stepper_motor_halfstep_PIO import StepperMotorPIO
from time import sleep

PIO_stepperleft = StepperMotorPIO(sm_id=0, base_pin=0, pwm_in=16, pwm_out=17, pwm_pct=0.3)
PIO_stepperright = StepperMotorPIO(sm_id=1, base_pin=4, pwm_in=18, pwm_out=19, pwm_pct=0.3)

start_delay = 0.003
stop_delay = 0.0005

PIO_stepperleft.start_sm()
PIO_stepperright.start_sm()

for i in range(100):
    PIO_stepperleft.update_delay(start_delay + (stop_delay - start_delay) / 100 * i)
    PIO_stepperright.update_delay(start_delay + (stop_delay - start_delay) / 100 * i)
    sleep(0.2)

PIO_stepperleft.stop()
PIO_stepperright.stop()

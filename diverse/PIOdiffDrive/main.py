from DiffDrivePIOPID import DiffDrivePIO
from PIOStepper import StepperMotorPIO
from PID import PID
from machine import Pin, ADC
from utime import sleep_ms, sleep

"""tuning"""
delay = 0.002         # your fastest safe delay (stall point + margin)
start_delay = delay * 4   # slow enough to start without stalling
ramp_ms = 1000
pwm_freq = 50_000
pwm_pct = 0.6
pid_period_us = 100   

pid = PID(kp=3.7, ki=0, kd=0, target=0, ldrleft=ADC(Pin(26)), ldrmiddle=ADC(Pin(27)), ldrright=ADC(Pin(28)))

motor_left = StepperMotorPIO(0, 0, 10, pwm_freq=pwm_freq, pwm_pct=pwm_pct)
motor_right = StepperMotorPIO(1, 4, 10, pwm_freq=pwm_freq, pwm_pct=pwm_pct)

diff = DiffDrivePIO(motor_left, motor_right, pid, pid_period_us=pid_period_us, base_delay=delay)

sleep_ms(1000)  # give the motors time to start up before ramping up speed


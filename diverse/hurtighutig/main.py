# main.py
import _thread
from time import ticks_ms, ticks_diff, sleep_us
from ramp import Ramp
from PID3 import PID
from multiplexer2 import MUX

# ---- settings ----
accel, deccel, start_rate, pwm = 2000, 4000, 500, 1
CRUISE = 600           # start slow on the track, then raise
MIN_RATE = 300
KP, KI, KD = 250, 0, 0  # KP in steps/s per sensor unit. Tune KP first
PIDdelay = 10000

mp = MUX(22, 19, 18, 28)        # create it exactly the way you do today
pid = PID(KP, KI, KD, 0, mp)

mr = Ramp([4, 5, 6, 7], deccel, accel, start_rate, pwm_pct=pwm)
ml = Ramp([0, 1, 2, 3], deccel, accel, start_rate, pwm_pct=pwm)

steer_out = 0.0         # shared value: core 1 writes it, core 0 reads it
running = True

def pid_core():
    global steer_out
    while running:
        steer_out = pid.PID_update(pid.deviance())
        sleep_us(PIDdelay)

def wheel_targets(cruise, steer):
    s = min(abs(steer), cruise - MIN_RATE)
    if steer >= 0:
        return cruise, cruise - s       # (left, right): right slows, turns right
    return cruise - s, cruise

_thread.start_new_thread(pid_core, ())

try:
    mr.start_step()
    ml.start_step()
    t0 = ticks_ms()
    while True:       # 15 second safety limit while testing
        ml.target, mr.target = wheel_targets(CRUISE, -steer_out)
        mr.service()
        ml.service()
finally:
    running = False
    mr.stop()
    ml.stop()
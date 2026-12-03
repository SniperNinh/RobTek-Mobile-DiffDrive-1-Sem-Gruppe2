from Robot import Robot

robot = Robot(
    motor_left_base = 0,
    motor_left_pwm = 18,
    motor_right_base = 4,
    motor_right_pwm = 17,
    pwm_freq = 44_000,
    max_pwm_pct = 0.2,
    min_delay = 0.001)


try:
    robot.start_driving()

except BaseException as e:
    robot.stop()
    print(e)
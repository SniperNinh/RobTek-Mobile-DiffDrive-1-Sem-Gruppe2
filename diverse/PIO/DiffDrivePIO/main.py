from Robot import Robot

robot = Robot(
    motor_left_base = 0,
    motor_left_pwm = 18,
    motor_right_base = 4,
    motor_right_pwm = 17,
    pwm_freq = 44_000,
    max_pwm_pct = 0.4,
    min_delay = 0.002)


try:
    robot.start_driving()

except BaseException as e:
    robot.stop()
    print(e)

#left = 884 (0.885), center = 879 (0.87586208), right = 772 (0.8793893)

#left = 482 (0.22), center = 515 (0.25172412), right = 347 (0.23358778)
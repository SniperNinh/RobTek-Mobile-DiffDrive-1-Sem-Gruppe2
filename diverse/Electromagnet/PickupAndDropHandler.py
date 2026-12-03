from electromagnetTestsAndPractice import Electromagnet
import time
from machine import Pin, PWM

class pickupAndDropHandler:
    
    def __init__(self, electromagnet):
        self.electromagnet = electromagnet
        self.servo = PWM(Pin("GP15", Pin.OUT))
        self.timeToTurnOboolean = bool(False)  # Initialize the timeToTurnOn variable

    def pickupWhite(self):
        if (self.timeToTurnOboolean):
            self.servo.init()
            i = 0
            while i < 5:
                self.electromagnet.firstPulse()
                self.electromagnet.turn_on(0.1)
                self.setservoAngle(90)  # Set servo to 110 degrees
                time.sleep(3)
                self.electromagnet.turn_off()
                self.setservoAngle(180)  # Set servo to 180 degrees
                print("Electromagnet is off")
                time.sleep(2)
                i = i + 1
            self.timeToTurnOn(False)  # Reset the timeToTurnOn variable to False after the operation
            self.servo.deinit()  # Deinitialize the servo PWM to free up resources
        else:
            print("Time to turn on is not set. Cannot perform pickupWhite operation.")

    def pickupRed(self):
        if (self.timeToTurnOboolean):
            self.servo.init()  # Initialize the servo PWM
            i = 0
            while i < 5:
                self.electromagnet.turn_on(1)
                time.sleep(0.2)
                self.electromagnet.turn_on(0.1)
                self.setservoAngle(90)  # Set servo to 110 degrees
                time.sleep(3)
                self.electromagnet.turn_off()
                self.setservoAngle(0)  # Set servo to 0 degrees
                print("Electromagnet is off")
                time.sleep(2)
                i = i + 1
            self.timeToTurnOn(False)  # Reset the timeToTurnOn variable to False after the operation
            self.servo.deinit()  # Deinitialize the servo PWM to free up resources
        else:
            print("Time to turn on is not set. Cannot perform pickupRed operation.")

    def setservoAngle(self, angle):
        duty = int(1638 + (angle / 180) * (7864 - 1638))
        self.servo.duty_u16(duty)

    def timeToTurnOn(self, bool):
        self.timeToTurnOnboolean = bool
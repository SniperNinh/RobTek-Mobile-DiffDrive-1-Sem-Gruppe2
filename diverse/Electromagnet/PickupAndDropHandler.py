from electromagnetTestsAndPractice import Electromagnet
import time
from machine import Pin, PWM
from servo import Servo



class pickupAndDropHandler:
    
    def __init__(self, electromagnet):
        self.electromagnet = electromagnet
        self.servo=Servo(pin="GP17")
        self.timeToTurnOboolean = bool(True)  # Initialize the timeToTurnOn variable
        self.servodrop=Servo(pin="GP16")

    def pickupWhite(self):
        if (self.timeToTurnOboolean):
            i = 0
            while i < 5:
                self.electromagnet.turn_on(0.4)
                time.sleep(0.5)
                self.electromagnet.turn_on(1)
                time.sleep(0.3)
                self.electromagnet.turn_on(0.2)
                self.servo.move_smooth(180, speed=1) # Set servo to 110 degrees
                time.sleep(3)
                self.electromagnet.turn_off()
                self.servo.move_smooth(90, speed=1)  # Set servo to 180 degrees
                print("Electromagnet is off")
                time.sleep(2)
                i = i + 1
                print(i)
            self.timeToTurnOn(False)  # Reset the timeToTurnOn variable to False after the operation
        else:
            print("Time to turn on is not set. Cannot perform pickupWhite operation.")

    def pickupRed(self):
        if (self.timeToTurnOboolean):
           
            i = 0
            while i < 5:
                self.electromagnet.turn_on(0.4)
                time.sleep(0.5)
                self.electromagnet.turn_on(1)
                time.sleep(0.3)
                self.electromagnet.turn_on(0.2)
                self.servo.move_smooth(0, speed=1)  # Set servo to 110 degrees
                time.sleep(3)
                self.electromagnet.turn_off()
                self.servo.move_smooth(90, speed=1)  # Set servo to 0 degrees
                print("Electromagnet is off")
                time.sleep(2)
                i = i + 1
            self.timeToTurnOn(False)  # Reset the timeToTurnOn variable to False after the operation
            
        else:
            print("Time to turn on is not set. Cannot perform pickupRed operation.")

    def setservoAngle(self, angle):
        duty = int(1638 + (angle / 180) * (7864 - 1638))
        self.servo.angle_to_u16_duty(duty)

    def timeToTurnOn(self, bool):
        self.timeToTurnOnboolean = bool
        
    def dropOffWhite(self):
        self.servodrop.move(0)
        time.sleep(2)
        self.servodrop.move(90)
        time.sleep(2)
        
    def dropOffRed(self):
        self.servodrop.move(180)
        time.sleep(2)
        self.servodrop.move(90)
        time.sleep(2)
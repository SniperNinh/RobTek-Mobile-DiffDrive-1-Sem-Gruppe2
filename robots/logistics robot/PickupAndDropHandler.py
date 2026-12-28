from electromagnetTestsAndPractice import Electromagnet
import time
from machine import Pin, PWM
from servo import Servo



class pickupAndDropHandler:
    
    def __init__(self, electromagnet):
        self.electromagnet = electromagnet
        self.servo=Servo(pin="GP8")
        self.servo.move_smooth(80, speed=1)
        self.timeToTurnOboolean = bool(True)  # Initialize the timeToTurnOn variable
        self.servodrop=Servo(pin="GP9")
        
  
        

    def pickupWhite(self):
        if (self.timeToTurnOboolean):
            i = 0
            while i < 5:
                self.electromagnet.turn_on(0.4)
                print("magnet on")
                time.sleep(0.5)
                self.electromagnet.turn_on(1)
                time.sleep(0.3)
                self.electromagnet.turn_on(0.2)
                time.sleep(1)
                self.servo.move_smooth(173, speed=1) # Set servo to 110 degrees
                time.sleep(1.5)
                self.electromagnet.turn_off()
                print("Electromagnet is off")
                self.servo.move_smooth(82, speed=2)  # Set servo to 180 degrees
                i = i + 1
            self.timeToTurnOn(False)  # Reset the timeToTurnOn variable to False after the operation
        else:
            print("Time to turn on is not set. Cannot perform pickupWhite operation.")

    def pickupRed(self):
        if (self.timeToTurnOboolean):
           
            i = 0
            while i < 5:
                time.sleep(1)
                self.electromagnet.turn_on(0.4)
                print("magnet on")
                time.sleep(0.5)
                self.electromagnet.turn_on(1)
                time.sleep(0.3)
                self.electromagnet.turn_on(0.2)
                self.servo.move_smooth(5, speed=1)  # Set servo to 110 degrees
                time.sleep(1.5)
                self.electromagnet.turn_off()
                self.servo.move_smooth(85, speed=1)  # Set servo to 0 degrees
                print("Electromagnet is off")
                self.servo.move_smooth(5, speed=1)
                i = i + 1
            self.timeToTurnOn(False)  # Reset the timeToTurnOn variable to False after the operation
            
        else:
            print("Time to turn on is not set. Cannot perform pickupRed operation.")

    """def setservoAngle(self, angle):
        duty = int(1638 + (angle / 180) * (7864 - 1638))
        self.servo.duty_u16(duty)"""

    def timeToTurnOn(self, bool):
        self.timeToTurnOnboolean = bool
        
    def dropOffWhite(self):
        
        i = 0
        while i < 5:
            self.servodrop.move_smooth(130, speed=2)
            time.sleep(2)
            self.servodrop.move_smooth(8, speed=2)
            time.sleep(2)
            i = i + 1
        
        
    def dropOffRed(self):
        self.servodrop.move_smooth(180, speed=0.75)
        time.sleep(2)
        self.servodrop.move_smooth(90, speed=0.75)
        time.sleep(2)
    def fullReset(self): 
        self.servo.move_smooth(10, speed=1)
        self.servodrop.move_smooth(80, speed=1)
        self.electromagnet.turn_off()

    def dropservoreset(self):
        self.servodrop.move(120)
        time.sleep(0.6)
        self.servodrop.move(10)

    def dropOnePickOne(self):
        self.electromagnet.turn_on(0.4)
        print("magnet on")
        time.sleep(0.5)
        self.electromagnet.turn_on(1)
        time.sleep(0.3)
        self.electromagnet.turn_on(0.2)
        time.sleep(1)
        self.servo.move_smooth(173, speed=1) # Set servo to 110 degrees
        time.sleep(1.5)
        self.electromagnet.turn_off()
        print("Electromagnet is off")
        self.servo.move_smooth(82, speed=2)
        self.servodrop.move_smooth(120, speed=0.75)
        time.sleep(0.6)
        self.servodrop.move_smooth(10, speed=.75)
from electromagnetTestsAndPractice import Electromagnet
from PickupAndDropHandler import pickupAndDropHandler
import time
from machine import Pin, PWM
electromagnet = Electromagnet("GP19", freq=16000)
pickupAndDrop_handler = pickupAndDropHandler(electromagnet)

while True:
    
    #pickupAndDrop_handler.servoReset()
    #pickupAndDrop_handler.resetServoAndMagnet()
   # electromagnet.turn_on(0)  # Set the timeToTurnOn variable to True
    #electromagnet.turn_off()  # Set the timeToTurnOn variable to True
    #pickupAndDrop_handler.timeToTurnOn(True)  # Set the timeToTurnOn variable to True
    pickupAndDrop_handler.pickupWhite()  # Call the pickupWhite method to perform the pickup operation
    #pickupAndDrop_handler.pickupRed()
    #pickupAndDrop_handler.dropOffRed()
    #pickupAndDrop_handler.dropOffWhite()

    
    
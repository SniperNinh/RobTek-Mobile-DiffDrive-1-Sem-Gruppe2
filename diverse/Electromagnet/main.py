from electromagnetTestsAndPractice import Electromagnet
from PickupAndDropHandler import pickupAndDropHandler
import time
from machine import Pin, PWM
electromagnet = Electromagnet("GP5", freq=16000)
pickup_handler = pickupAndDropHandler(electromagnet)
while True:
    
    pickup_handler.timeToTurnOn(True)  # Set the timeToTurnOn variable to True
    pickup_handler.pickupWhite()  # Call the pickupWhite method to perform the pickup operation
   
    
       
       
      
        
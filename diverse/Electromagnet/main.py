from electromagnetTestsAndPractice import Electromagnet
import time
from machine import Pin, PWM
electromagnet = Electromagnet("GP5", freq=16000)


i = 0
while True:
    

    electromagnet.turn_on(1)
    time.sleep(0.2)
    electromagnet.turn_on(0.1)
    time.sleep(3)
    electromagnet.turn_off()
    print("Electromagnet is off")
    time.sleep(2)
    i=i+1
    if i == 5:
        print(i)
        break
       
       
      
        


from machine import Pin
import time
from ArmN import ServoControl
Stop = Pin(2, Pin.OUT)
State2 = Pin(27, Pin.OUT)
Wait = Pin(18,Pin.IN)
Left = Pin(36,Pin.IN)
Right = Pin(39,Pin.IN)

M = ServoControl(14, 25, 26, 33, 12)
Stop.on()
time.sleep(0.5)
Stop.off()

M.BackMiddle()
Count = 0
while 1:
  time.sleep(0.05)
  if Wait.value() == 1:
    while 1:
      time.sleep(0.05)
      if Wait.value() == 0:
        time.sleep(0.5)
        break
  if Left.value() == 0 or Right.value() == 0:
    if Left.value() == 0 and Right.value() == 1:
      time.sleep(0.2)
      Stop.on()
      if Count > 2:
        M.GrabLow()
        if M.If_Grab() == 1:
          M.Grab()
          M.Pack()
        M.MoveServo(1, -14, 1)
        M.BackMiddle()
        M.GrabHigh(0)
        if M.If_Grab() == 1:
          M.Grab()
          M.Pack()
      else:
        M.GrabLow()
        M.Grab()
        M.Pack()
        M.GrabHigh(0)
        M.Grab()
        M.Pack()
      Stop.off()
      M.MoveServo(1, -14, 1)
      M.BackMiddle()
      Count += 1
      time.sleep(2)
    if Right.value() == 0 and Left.value() == 1:
      time.sleep(0.2)
      Stop.on()
      if Count > 2:
        M.GrabLow(0)
        if M.If_Grab() == 1:
          M.Grab()
          M.Pack()
        M.MoveServo(1, -14, 1)
        M.BackMiddle()
        M.GrabHigh()
        if M.If_Grab() == 1:
          M.Grab()
          M.Pack()
      else:
        M.GrabLow(0)
        M.Grab()
        M.Pack()
        M.GrabHigh()
        M.Grab()
        M.Pack()
      Stop.off()
      M.MoveServo(1, -14, 1)
      M.BackMiddle()
      Count += 1
      time.sleep(2)
  if Count == 6:
    break
    

from Auto import WalkMap
from machine import Pin
import time
Stop = Pin(2, Pin.OUT)
M = WalkMap(14, 25, 26, 33, 12)
while 1:
  if Wait.value() == 1:
    Stop.on()
    M.ScanAround()
    Stop.off()
    time.sleep(0.2)







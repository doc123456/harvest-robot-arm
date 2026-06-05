from machine import Pin
State = Pin(2, Pin.OUT)
State.off()

import time
from Auto import WalkMap
from neopixel import NeoPixel
pin = Pin(19, Pin.OUT)
np = NeoPixel(pin, 1)
np[0] = (255,255,255)
np.write()
M = WalkMap(14, 25, 26, 33, 12)
M.BackMiddle()

State.on()
Grab = Pin(34, Pin.IN)

GrabList = ['10', '01', '10', '10', '01', '10']
GrabCount = 0
time.sleep(0.5)
State.off()

while 1:
  if Grab.value() == 1: 
    M.Grab_AB(GrabList[GrabCount])
    State.on()
    time.sleep(1)
    State.off()
    GrabCount += 1
    if GrabCount == 6:
      break

while 1:
  time.sleep(0.1)
  if Grab.value() == 1:
    M.ScanAround()
    State.on()
    time.sleep(1)
    State.off()


















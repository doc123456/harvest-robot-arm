from machine import Pin, PWM
import time
class ServoContorl():
  def __init__(self, M1P, M2P, M3P, GP, SP):
    self.M1 = PWM(Pin(M1P), freq=50, duty=0)
    self.M2 = PWM(Pin(M2P), freq=50, duty=0)
    self.M3 = PWM(Pin(M3P), freq=50, duty=0)
    self.G = PWM(Pin(GP), freq=50, duty=0)
    self.S = PWM(Pin(SP), freq=50, duty=0)
    self.ServoList = [self.M1, self.M2, self.M3, self.G, self.S]
    self.M1List = [-2]
    self.M2List = [-22]
    self.M3List = [-61]
    self.GList = [15]
    self.SList = []
    self.DataList = [self.M1List, self.M2List, self.M3List, self.GList, self.SList]
  def Servo(self, servo, angle, speed = 3):
    servo -= 1
    SpeedList = [0, 1/30, 1/45, 1/60, 1/75, 1/90]
    Last = self.DataList[servo][-1]
    self.DataList[servo].pop(0)
    Current = angle
    self.DataList[servo].append(Current)
    State = 1 if Last < Current else -1
    for Spin in range(Last, Current, State):
      self.ServoList[servo].duty(int(((Spin+90)*2/180+0.5)/20*1023))
      time.sleep(SpeedList[speed])
      print(Spin)
    return 0
M = ServoContorl(25, 26, 27, 14, 13)
'''M.Servo(1, -3)'''
while True:
  time.sleep(0.01)
  M.Servo(1, 12)
  time.sleep(0.2)
  M.Servo(1, 32)
  time.sleep(0.2)
  M.Servo(2, -60)
  time.sleep(0.2)
  M.Servo(2, -100)
  time.sleep(0.2)
  M.Servo(3, -60)
  time.sleep(0.2)
  M.Servo(3, -20)



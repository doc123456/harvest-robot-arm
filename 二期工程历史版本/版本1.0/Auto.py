from Arm import ServoControl
from machine import Pin
import time
LED = Pin(15, Pin.OUT)
LED.on()
class WalkMap(ServoControl):
    def __init__(self, M1P, M2P, M3P, GP, SP):
      super().__init__(M1P, M2P, M3P, GP, SP)
    def If_Grab(self):
        LED.off()
        Data = super().GetColor()
        print(Data)
        LED.on()
        if Data[0] > Data[1] and Data[2] < Data[3]:
          return 1
        if Data[0] < Data[1] and Data[2] < Data[3]:
          return 0
    def AutoAdjustIn(self):
        T1 = time.time()
        D = super().GetDistance()
        if min(D) > 280:
          return 0
        while D[0] > D[1]:
          time.sleep(0.1)
          T2 = time.time()
          if T2 - T1 > 3:
            return 0
          D = super().GetDistance()
          super().TurnRight(1)
        while D[1] > D[0]:
          time.sleep(0.1)
          T2 = time.time()
          if T2 - T1 > 3:
            return 0
          D = super().GetDistance()
          super().TurnLeft(1)
            
    def Grab_AB(self, PosMode = '10', Auto = False):
      if PosMode == '10':
        super().LookLow_R()
        self.AutoAdjustIn()
        if super().AutoForward_Low() == 1:
          if self.If_Grab() == 0:
            super().LookLow_R()
          else:
            super().Grab()
            if self.If_Grab() == 0:
              super().Ease()
            super().Pack()
        else:
          super().LookLow_R()
        super().BackMiddle()
        
        super().LookHigh_L()
        self.AutoAdjustIn()
        if super().AutoForward_High() == 1:
          if self.If_Grab() == 0:
            super().LookHigh_L()
          else:
            super().Grab()
            if self.If_Grab() == 0:
              super().Ease()
          super().Pack()
        else:
          super().LookHigh_L()
        super().BackMiddle()
      if PosMode == '01':
        super().LookLow_L()
        self.AutoAdjustIn()
        if super().AutoForward_Low() == 1:
          if self.If_Grab() == 0:
            super().LookLow_L()
          else:
            super().Grab()
            if self.If_Grab() == 0:
              super().Ease()
          super().Pack()
        else:
          super().LookLow_L()
        super().BackMiddle()
        
        super().LookHigh_R()
        self.AutoAdjustIn()
        if super().AutoForward_High() == 1:
          if self.If_Grab() == 0:
            super().LookHigh_R()
          else:
            super().Grab()
            if self.If_Grab() == 0:
              super().Ease()
          super().Pack()
        else:
          super().LookHigh_R()
        super().BackMiddle()
    def ScanAround(self):
      State = True
      LastAngle = -30
      while State:
        super().LookLow_R(LastAngle)
        super().MoveServo(3, 75)
        while min(super().GetDistance()) > 200:
          if len(self.SList) > 25:
            self.M1List = [self.M1List[-1]]
            self.M2List = [self.M2List[-1]]
            self.M3List = [self.M3List[-1]]
            self.GList = [self.GList[-1]]
            self.SList = [self.SList[-1]]
            self.DataList = [self.M1List, self.M2List, self.M3List, self.GList, self.SList]
          super().TurnLeft(1)
          LastAngle = self.SList[-1]
          if self.SList[-1] > 38:
            State = False
            break
        if State == True:
          self.AutoAdjustIn()
          super().AutoForward_Low()
          if self.If_Grab() == 0:
            super().MoveServo(1, 40)
            LastAngle += 15
            super().LookLow_R(LastAngle)
            super().MoveServo(3, 75)
          else:
            super().Grab()
            if self.If_Grab() == 0:
              super().BackMiddle()
            else:
              super().Pack()
            super().BackMiddle()
      super().BackMiddle()





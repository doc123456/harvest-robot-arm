
from machine import Pin, PWM, SoftI2C
from vl53l0x import VL53L0X
from tcs34725 import TCS34725
from machine import UART
import time
class ServoControl:
    def __init__(self, M1P, M2P, M3P, GP, SP):
        self.LED = Pin(15, Pin.OUT)
        self.LED.on()
        self.uart = UART(2,115200)
        self.i2c = SoftI2C(sda=Pin(5), scl=Pin(4))
        self.i2c1 = SoftI2C(sda=Pin(22), scl=Pin(23))
        self.i2c2 = SoftI2C(sda = Pin(21), scl = Pin(19))
        self.Color = TCS34725(self.i2c2, 41)
        self.sensor1 = VL53L0X(self.i2c1)
        self.sensor2 = VL53L0X(self.i2c)
        self.State = 0
        self.PackNumber = 0
        self.M1 = PWM(Pin(M1P), freq=50, duty=0)
        self.M2 = PWM(Pin(M2P), freq=50, duty=0)
        self.M3 = PWM(Pin(M3P), freq=50, duty=0)
        self.G = PWM(Pin(GP), freq=50, duty=0)
        self.S = PWM(Pin(SP), freq=50, duty=0)
        self.ServoList = [self.M1, self.M2, self.M3, self.G, self.S]
        self.M1List = [-13]
        self.M2List = [85]
        self.M3List = [-33]
        self.GList = [1]
        self.SList = [3]
        self.DataList = [self.M1List, self.M2List, self.M3List, self.GList, self.SList]
        self.TimeOut = 0
        
    def _MoveServoGroup(self, servolist, anglelist, MoveSpeed = 6):
        if MoveSpeed > 9:
            MoveSpeed = 9
        Speedlist = [130,110,90,70,60,50,40,30,20,10]
        Unused = []
        for index in range(len(servolist)):
            if len(self.DataList[servolist[index] - 1]) == 100:
                self.DataList[servolist[index] - 1] = [self.DataList[servolist[index] - 1][-2], self.DataList[servolist[index] - 1][-1]]
            self.DataList[servolist[index] - 1].append(anglelist[index])
            Unused.append([])
            Unused[-1].append(servolist[index])
            Unused[-1].append(self._EqualSplit(self.DataList[servolist[index] - 1][-2],self.DataList[servolist[index] - 1][-1],Speedlist[MoveSpeed - 1]))
        for index1 in range(len(Unused[0][1])):
            time.sleep(0.01)
            for index2 in range(len(Unused)):
                self.ServoList[Unused[index2][0] - 1].duty(int(((Unused[index2][1][index1] + 90) * 2 / 180 + 0.5) / 20 * 1023))
        return None
    
    def GetColor(self):
        self.LED.off()
        Data = self.Color.read(True)
        self.LED.on()
        return Data
    
    def GetDistance(self):
        D1 = self.sensor1.read()
        D2 = self.sensor2.read()
        if D1 < 100:
          D1 = D1 - 30
        if 100 < abs(D1 - D2) and min([D1, D2]) < 60:
          self.Grab()
          self.Ease()
        return [D1, D2]

    def _EqualSplit(self, start, end, pieces):
        one = (end - start) / pieces
        temp = []
        for i in range(pieces + 1):
            temp.append(start + one * i)
        return temp

    def _Servo(self, servo, angle, speed=1):
        servo -= 1
        SpeedList = [1 / 2, 1 / 50, 1 / 100, 1 / 150, 1 / 200, 1 / 250, 1 / 300, 1 / 350]
        Last = self.DataList[servo][-1]
        if len(self.DataList[servo]) == 100:
            self.DataList[servo] = self.DataList[servo][-1]
        self.DataList[servo].pop(0)
        Current = angle
        self.DataList[servo].append(Current)
        State = 1 if Last < Current else -1
        for Spin in range(Last, Current, State):
            self.ServoList[servo].duty(int(((Spin + 90) * 2 / 180 + 0.5) / 20 * 1023))
            time.sleep(SpeedList[speed])
        return None

    def Pack(self):
        self._Servo(1, -14, 2)
        self._MoveServoGroup([1,2,3,4,5], [0,-50,40,0,7],3)
        self.Ease()
        self.PackNumber += 1

    def BackMiddle(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-24,0,5],3)
        return None

    def Ease(self):
        self._Servo(4,-40)
        return None
    
    def Grab(self):
        self._Servo(4,5)
        return None

    def TurnLeft(self, angle = 8):
        angle = self.SList[-1] + angle
        if angle > 95:
          return False
        self._Servo(5, angle)
        return None

    def TurnRight(self, angle = 8):
        angle = self.SList[-1] - angle
        if angle < -95:
          return False
        self._Servo(5, angle)
        return None
        
    def AutoForward_High(self, TargetDistance = 25):          
        self._MoveServoGroup([1,2,3,4,5],[5,80,34,-50,self.SList[-1]], 1)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [10,70,31,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [12,65,29,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [15,60,28,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [18,50,20,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [21,43,16,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [24,35,12,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [27,27,9,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [30,20,5,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        return 0

    def AutoForward_Low(self, TargetDistance = 30):
        self._MoveServoGroup([1,2,3,4,5], [60,72,78,-50,self.SList[-1]],1)
        if min(self.GetDistance()) < TargetDistance:
          return 1
          time.sleep(0.05)
        self._MoveServoGroup([1,2,3,4,5], [58,58,64,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [58,50,58,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [58,45,52,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [58,39,45,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [58,35,36,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        self._MoveServoGroup([1,2,3,4,5], [58,26,28,-50,self.SList[-1]],4)
        time.sleep(0.05)
        if min(self.GetDistance()) < TargetDistance:
          return 1
        return 0
        
    def MoveServo(self, servo, angle, speed=1):
        self._Servo(servo, angle, speed)
        return None
        
    def GrabHigh(self, Left = 1):
        if Left == 1:
          self.MoveServo(5, 63, 2)
        if Left == 0:
          self.MoveServo(5, -53, 2)
        self.AutoForward_High()
        
    def Grab_C(self,Left = 1):
        angle = 63
        if Left == 0:
          angle = -53
        self._MoveServoGroup([1,2,3,4,5], [57,18,-72,-37,angle],4)
        self._MoveServoGroup([1,2,3,4,5], [60,20,-78,-40,angle],4)
        
    def GrabLow(self, Left = 1):
      if Left == 1:
        self.MoveServo(5, 63, 2)
      if Left == 0:
        self.MoveServo(5, -53, 2)
      self.AutoForward_Low()
      
    def If_Grab(self):
        Data = self.GetColor()
        if Data[0] > Data[1] and Data[2] < Data[3]:
          return 1
        if Data[0] < Data[1] and Data[2] < Data[3]:
          return 0







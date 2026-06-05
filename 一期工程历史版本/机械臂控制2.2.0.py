from machine import Pin, PWM, I2C
from ssd1306 import SSD1306_I2C

from machine import UART
import time


class ServoContorl:
    def __init__(self, M1P, M2P, M3P, GP, SP):
        self.uart=UART(2,115200)
        self.i2c = I2C(sda=Pin(5), scl=Pin(4))
        self.oled = SSD1306_I2C(128, 64, i2c, addr=0x3c) 
        self.State = 0
        self.M1 = PWM(Pin(M1P), freq=50, duty=0)
        self.M2 = PWM(Pin(M2P), freq=50, duty=0)
        self.M3 = PWM(Pin(M3P), freq=50, duty=0)
        self.G = PWM(Pin(GP), freq=50, duty=0)
        self.S = PWM(Pin(SP), freq=50, duty=0)
        self.ServoList = [self.M1, self.M2, self.M3, self.G, self.S]
        self.M1List = [-13]
        self.M2List = [85]
        self.M3List = [-33]
        self.GList = [15]
        self.SList = [59]
        self.DataList = [self.M1List, self.M2List, self.M3List, self.GList, self.SList]
    def EqualSplit(self, start, end, pieces):
        one = (end - start) / pieces
        temp = []
        for i in range(pieces + 1):
            temp.append(start + one * i)
        return temp
    def _Servo(self, servo, angle, speed=3):
        servo -= 1
        SpeedList = [0, 1 / 50, 1 / 100, 1 / 150, 1 / 200, 1 / 250, 1 / 300, 1 / 350]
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
    def MoveServo(self, servo, angle, speed=3):
        self._Servo(servo, angle, speed)
    def LookRight(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-4,-40,-2],1)
        self.State = 1
    def LookLeft(self):
        self._MoveServoGroup([1,2,3,4,5], [8,-84,14,-40,-2],1)
        self.State = -1
    def BackMiddle(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-24,-40,61],1)
        self.State = 0
    def Map(self, InputList):
        A1 = InputList[0] * (2 / 3) - 6
        A2 = InputList[1] * (2 / 3)
        A3 = 5 - InputList[2] * (2 / 3)
        A4 = InputList[3]
        A5 = InputList[4] * (2 / 3) + 61
        A1 = -78 if A1 < -78 else A1
        A1 = 64 if A1 > 64 else A1
        A2 = -82 if A2 < -82 else A2
        A2 = 82 if A2 > 82 else A2
        A3 = -75 if A3 < -75 else A3
        A3 = 85 if A3 > 85 else A3
        A5 = -62 if A5 < -62 else A5
        A5 = 61 if A5 > 61 else A5
        return [A1, A2, A3, A4, A5]
    def MoveServoGroup(self, servolist, anglelist, MoveSpeed = 6):
        self._MoveServoGroup(self, servolist, anglelist, MoveSpeed)
    def _MoveServoGroup(self, servolist, anglelist, MoveSpeed = 6):
        if MoveSpeed > 9:
            MoveSpeed = 9
        Speedlist = [100,90,80,70,60,50,40,30,20,10]
        Unused = []
        for index in range(len(servolist)):
            if len(self.DataList[servolist[index] - 1]) == 100:
                self.DataList[servolist[index] - 1] = [self.DataList[servolist[index] - 1][-2], self.DataList[servolist[index] - 1][-1]]
            self.DataList[servolist[index] - 1].append(anglelist[index])
            Unused.append([])
            Unused[-1].append(servolist[index])
            Unused[-1].append(self.EqualSplit(self.DataList[servolist[index] - 1][-2],self.DataList[servolist[index] - 1][-1],Speedlist[MoveSpeed - 1]))
        for index1 in range(len(Unused[0][1])):
            time.sleep(0.01)
            for index2 in range(len(Unused)):
                self.ServoList[Unused[index2][0] - 1].duty(int(((Unused[index2][1][index1] + 90) * 2 / 180 + 0.5) / 20 * 1023))
    def ThrowAway(self):
        self.MoveServoGroup_new([1,2,3,4,5], [-14,0,-24,-60,61], 8)
        time.sleep(0.5)
        self.BackMiddle()
    def Grab(self):
        self.MoveServo(4,-40)
    def Ease(self):
        self.MoveServo(4,-80)
    def TurnLeft(self, angle = 8):
        angle = self.SList[-1] + angle
        if angle > 61:
          return False
        self._Servo(5, angle)
    def TurnRight(self, angle = 8):
        angle = self.SList[-1] - angle
        if angle < -62:
          return False
        self._Servo(5, angle)
    def LookUpper(self, angle = 8):
        if self.State == 1:
          angle = -angle
        if angle < -55 or angle > 60:
          return False
        angle = self.M3List[-1] - angle
        self._Servo(3, angle)
    def LookLower(self, angle = 8):
        if self.State == 1:
          angle = -angle
        if angle < -55 or angle > 60:
          return False
        angle = self.M3List[-1] + angle
        self._Servo(3, angle)
    def SelfAdjust(self):
        
        LR_Angle = 10
        UP_Angle = 10
        lasttext = "M"
        while True:
            uart.write('Ask for LR_position')
            time.sleep(0.5)
            if uart.any():
                text=uart.read(128)
                if text == "OK":
                    break
                if text == lasttext:
                    if text == "R":
                        self.TurnRight(LR_Angle)
                    if text == "L":
                        self.TurnLeft(LR_Angle)
                else:
                    if LR_Angle > 1:
                        LR_Angle -= 1
        while True:
            uart.write('Ask for UD_position')
            time.sleep(0.5)
            if uart.any():
                text=uart.read(128)
                if text == "OK":
                    break
                if text == lasttext:
                    if text == "U":
                        self.LookUpper(UD_Angle)
                    if text == "D":
                        self.LookLower(UD_Angle)
                else:
                    if UD_Angle > 1:
                        UD_Angle -= 1
                    
M = ServoContorl(14, 25, 26, 33, 12)
M.BackMiddle()









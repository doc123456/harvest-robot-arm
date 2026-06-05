from machine import Pin, PWM, I2C
from ssd1306 import SSD1306_I2C
from vl53l0x import VL53L0X
from machine import UART
import time
'''四自由度数字舵机控制代码v3.0.2
遵守GPL开源协议
二次传播请注明原作者
原作者不承担代码使用后带来的任何风险
太原理工大学 机械H2301 方墨染
联系方式（QQ）：1433091684'''
class ServoContorl:
    def __init__(self, M1P, M2P, M3P, GP, SP):
        self.uart=UART(2,115200)
        self.i2c = I2C(sda=Pin(5), scl=Pin(4))
        self.i2c1 = I2C(sda=Pin(22), scl=Pin(23))
        self.sensor1 = VL53L0X(self.i2c1)
        self.sensor2 = VL53L0X(self.i2c)
        self.oled = SSD1306_I2C(128, 64, self.i2c, addr=0x3c) 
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

    def GetDistance(self):
        D1 = self.sensor1.read()
        D2 = self.sensor2.read()
        self.oled.fill(0)
        self.oled.text("Distance:", 0, 0)
        self.oled.text(str(int((D1 + D2) / 2)) + "mm", 72, 0)
        self.oled.show()
        return [D1, D2 - 30]
      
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
        return None

    def MoveServo(self, servo, angle, speed=3):
        self._Servo(servo, angle, speed)
        return None

    def LookRight(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-4,-85,-2],1)
        self.State = 1
        return None

    def LookLeft(self):
        self._MoveServoGroup([1,2,3,4,5], [8,-84,14,-85,-2],1)
        self.State = -1
        return None

    def BackMiddle(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-24,-40,61],1)
        self.State = 0
        return None
    
    def Drop(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,28,-24,-40,61],1)
        self.State = 0
        return None
    
    def BackMiddle_1(self):
        self._MoveServoGroup([1,2,3,4,5], [-15,87,-25,-41,60],1)
        return None
    
    def TurnGround_R(self):
        self.State = 1
        self._MoveServoGroup([1,2,3,4,5], [60,60,67,-85,-2],1)
    
    def TurnGround_L(self):
        self.State = -1
        self._MoveServoGroup([1,2,3,4,5], [-70,-67,-71,-85,-2],1)
    
    def GetAngle(self):
        A1 = (self.M1List[-1] + 6) * 1.5
        A2 = self.M2List[-1] * 1.5
        A3 = (5 - self.M3List[-1]) * 1.5
        A4 = self.GList[-1]
        A5 = (self.SList[-1] - 61) * 1.5
        return [A1, A2, A3, A4, A5]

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
        anglelist = self.Map(anglelist)
        self._MoveServoGroup(servolist, anglelist, MoveSpeed)
        return None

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
        return None
    
    def ThrowAway(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,0,-24,-60,61], 8)
        time.sleep(0.5)
        self.BackMiddle()
        return None
    
    def LookLeft_High(self):
        self.LookLeft()
        self.LookUpper(28)
        return None
        
    def LookRight_High(self):
        self.LookRight()
        self.LookUpper(28)
        return None
        
    def Grab(self):
        self.MoveServo(4,-40)
        return None

    def Ease(self):
        self.MoveServo(4,-80)
        return None

    def TurnLeft(self, angle = 8):
        angle = self.SList[-1] + angle
        if angle > 61:
          return False
        self._Servo(5, angle)
        return None

    def TurnRight(self, angle = 8):
        angle = self.SList[-1] - angle
        if angle < -62:
          return False
        self._Servo(5, angle)
        return None

    def LookUpper(self, angle = 8):
        if self.State == 1:
          angle = -angle
        if angle < -55 or angle > 60:
          return False
        angle = self.M3List[-1] - angle
        self._Servo(3, angle)
        return None

    def LookLower(self, angle = 8):
        if self.State == 1:
          angle = -angle
        if angle < -55 or angle > 60:
          return False
        angle = self.M3List[-1] + angle
        self._Servo(3, angle)
        return None
    
    def Run(self):
        while True:
            if self.uart.any():
                text = self.uart.read(128)
                print(text)
                if "E" in text:#左边低
                    self.LookLeft()
                if "F" in text:#右边低
                    self.LookRight()
                if "G" in text:#左边高
                    self.LookLeft_High()
                if "H" in text:#右边高
                    self.LookRight_High()
                uart.write("A")#向树莓派发送A表示开始摄像头扫描
                time.sleep(1)
                text = self.uart.read(128)
                if "N" in text:#如果视野内无目标，收到N
                    continue
                self.AutoGrab()
                self.Drop()
                self.Ease()
                self.BackMiddle()
            self.BackMiddle_1()
            time.sleep(0.05)
            self.BackMiddle()
            time.sleep(0.05)
            
    def AutoGrab(self, Dynamic = False):
        State_UD = 0
        State_LR = 0
        LR_Angle = 2
        UD_Angle = 2
        D = self.GetDistance()
        while True:
            D = self.GetDistance()
            if self.uart.any():
                text=self.uart.read(128)
                if "C" not in  text:
                    text = str(text).split(";")[0].split(",")
                    text = [text[0][-1], text[-1]]
                    if text[1] == "D":
                        self.TurnRight(LR_Angle)
                    if text[1] == "U":
                        self.TurnLeft(LR_Angle)
                    if text[0] == "R":
                        self.LookUpper(UD_Angle)
                    if text[0] == "L":
                        self.LookLower(UD_Angle)
                if ((D[0] + D[1]) / 2) > 80:
                    Angle_one = self.DataList[0][-1]
                    Angle_two = self.DataList[1][-1]
                    if -70 < Angle_one < 60:
                        if self.State > 0:
                            self.MoveServo(1, self.DataList[0][-1] + 2)
                        else:
                            self.MoveServo(1, self.DataList[0][-1] - 2)
                    if self.DataList[1][-1] < 0:
                        self.MoveServo(2, self.DataList[1][-1] + 2)
                    else:
                        self.MoveServo(2, self.DataList[1][-1] - 2)
                else:
                    self.uart.write("S")
                    self.Grab()
                    self.BackMiddle()
                    break
        return None
M = ServoContorl(14, 25, 26, 33, 12)
M.Run()

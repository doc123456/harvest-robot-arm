from machine import Pin, PWM, I2C
from ssd1306 import SSD1306_I2C
from vl53l0x import VL53L0X
from machine import UART
import time
import math



class ServoContorl:
    def __init__(self, M1P, M2P, M3P, GP, SP):
        self.uart=UART(2,115200)
        self.i2c = I2C(sda=Pin(5), scl=Pin(4))
        self.i2c1 = I2C(sda=Pin(22), scl=Pin(23))
        self.DistanceSensor = VL53L0X(i2c)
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
        self.l1=27.7
        self.l2=12.9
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
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-4,-40,-2],1)
        self.State = 1
        return None

    def LookLeft(self):
        self._MoveServoGroup([1,2,3,4,5], [8,-84,14,-40,-2],1)
        self.State = -1
        return None

    def BackMiddle(self):
        self._MoveServoGroup([1,2,3,4,5], [-14,88,-24,-40,61],1)
        self.State = 0
        return None
    
    def TurnGround(self):
        self._MoveServoGroup([1,2,3,4,5], [55,50,54,-40,-2],1)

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
        self._MoveServoGroup(self, servolist, anglelist, MoveSpeed)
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

    def SelfAdjust(self, Dynamic = False):
        State_UD = 0
        State_LR = 0
        LR_Angle = 10
        UP_Angle = 10
        lasttext0 = "M"
        lasttext1 = "M"
        while True:
            self.uart.write('Ask for position')
            time.sleep(0.5)
            if self.uart.any():
                text=uart.read(128)
                if text[0] != "OK":
                    if text[0] == lasttext0:
                        LR_Angle += 1
                        if text[0] == "R":
                            self.TurnRight(LR_Angle)
                        if text[0] == "L":
                            self.TurnLeft(LR_Angle)
                    else:
                        if LR_Angle > 1:
                            LR_Angle -= 1
                    lasttext0 = text[0]
                else:
                    State_LR = 1
                if test[1] != "OK":
                    if text[1] == lasttext1:
                        UD_Angle += 1
                        if text[1] == "U":
                            self.LookUpper(UD_Angle)
                        if text[1] == "D":
                            self.LookLower(UD_Angle)
                    else:
                        if UD_Angle > 1:
                            UD_Angle -= 1
                    lasttext1 = text[1]
                else:
                    State_UD = 1
            if State_UD and State_LR:
                self.oled.fill(0)
                self.oled.text("Located compeleted", 0, 0)
                if Dynamic:
                    self.oled.text("Angle Locked!", 8, 0)
                    break
        self.oled.show()
        return None
''' def transform(self,target):#计算基座下物体坐标
        if self.M1+self.M2<math.pi:
            target_y=(self.l1*math.cos(math.radians(self.M1)))+(self.l2*math.cos(math.radians(180-self.M2-self.M1)))+float(target[1])
            target_z=(self.l1*math.sin(math.radians(self.M1)))-(self.l2*math.sin(math.radians(180-self.M2-self.M1)))#+float(target[-1])
        else:
            target_y=self.l1*math.cos(math.radians(self.M1))+self.l2*math.cos(math.radians(-(180-self.M2-self.M1)))+float(target[1])
            target_z=self.l1*math.sin(math.radians(self.M1))+self.l2*math.sin(math.radians(-(180-self.M2-self.M1)))#+float(target[-1])
        target_x=0
        #print(target_z)
        transtarget=[target_x,target_y,target_z]

        return transtarget
    def a2_a4(self,a2):#夹子平行基座
        self.a2=a2
        if (self.a2+self.a3)<180:
        
            self.a4=self.a2+self.a3
        else:
            
            self.a4=self.a3-self.a2

        return self.a4'''
class trans():
    def __init__(self,a2,a3,a4):
        self.l1=27.7
        self.l2=12.9
      
        self.a2=a2
        self.a3=a3
        self.a4=a4
    def state(self):
        if self.a2<0:
            self.status=0
        else:
            self.status=1
        
    def tranangle(self):

        self.a2=math.radians(90-abs(self.a2))
        self.a3=math.radians(180-abs(self.a3))
        self.a4=self.a2+self.a3
        
    def transform(self,target):#计算基座下物体坐标
        self.tranangle()
        #print(self.a2,self.a3,self.a4)
        if self.a2+self.a3<math.pi:
            target_y=(self.l1*math.cos(self.a2))+(self.l2*math.cos(math.pi-self.a3-self.a2))+float(target[1])
            target_z=(self.l1*math.sin(self.a2))-(self.l2*math.sin(math.pi-self.a3-self.a2))#+float(target[-1])
        else:
            target_y=self.l1*math.cos(self.a2)+self.l2*math.cos(-(math.pi-self.a3-self.a2))+float(target[1])
            target_z=self.l1*math.sin(self.a2)+self.l2*math.sin(-(math.pi-self.a3-self.a2))#+float(target[-1])
        target_x=0
        #print(target_z)
        transtarget=[target_x,target_y,target_z]

        return transtarget
    def a2_a4(self):#夹子平行基座
        if (self.a2+self.a3)<math.pi:
        
            self.a4=self.a2+self.a3
        else:
            
            self.a4=self.a3+self.a2-math.pi
       
        return self.a4

    def angle(self,target):#角度计算
        transtarget=self.transform(target)
        #print(transtarget)
        self.state()
        print(self.a2,self.a3,self.a4)
        r=math.sqrt(float(transtarget[1])**2+float(transtarget[2])**2)
        a2_1=math.degrees(math.acos((self.l2**2-r**2-self.l1**2)/(-2*self.l1*r)))
        a3=math.degrees(math.acos((r**2-self.l1**2-self.l2**2)/(-2*self.l1*self.l2)))
        a2_2=math.degrees(math.acos(transtarget[1]/r))
        a2=a2_1+a2_2
        
        self.a2=math.radians(a2)
        self.a3=math.radians(a3)
        self.a4=self.a2_a4()
        
        
        
        #print(self.a2,self.a3,self.a4)
        a2=math.degrees(self.a2)
        a4=math.degrees(self.a4)
        '''a2=math.degrees(a2)
        a3=math.degrees(a3)
        a4=math.degrees(a4)'''

        a2=90-a2
        a3=180-a3
        if self.status==1:
            if (self.a2+self.a3)<math.pi:
                a4=180-a4
            else:
                a4=-a4
            anglelist=[a2,-a3,a4]
        elif self.status==0:
            if (self.a2+self.a3)<math.pi:
                a4=180-a4
            else:
                a4=-a4
            anglelist=[-a2,a3,a4]
        
        
        return anglelist          










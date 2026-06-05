from machine import Pin, PWM
import time
import _thread
import math


class ServoContorl:
    def __init__(self, Pinlist, L2list, Cor):
        self.len1 = L2list[0]
        self.len2 = L2list[1]
        self.radians2_limit = L2list[2]
        self.radians1_limit = L2list[3]
        self.minium = (
            len1**2
            + len2**2
            - round(math.cos(math.radians(radians2_limit[0])), 4) * len1 * len2 * 2
        ) ** 0.5
        self.maxium = self.len1 + self.len2
        M1P = Pinlist[0]
        M2P = Pinlist[1]
        M3P = Pinlist[2]
        GP = Pinlist[3]
        SP = Pinlist[4]
        self.CorList = [Cor]
        self.State = False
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
        self.SList = [0]
        self.DataList = [self.M1List, self.M2List, self.M3List, self.GList, self.SList]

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
        return 0

    def _ServoLock(self):
        while self.State == True:
            time.sleep(0.1)
            for index in range(1, 6):
                self._Servo(index, self.DataList[index - 1][-1])
        _thread.exit()
        print("thread exitted!")

    def LockState(self):
        self.State = True
        _thread.start_new_thread(self._ServoLock, ())
        return "Servo State Locked!"

    def UnlockState(self):
        self.State = False
        return "Servo State Unlocked!"

    def MoveServo(self, servo, angle, speed=1):
        self.UnlockState()
        self._Servo(servo, angle, speed)
        result = self.LockState()
        return result

    def MoveServoGroup(self, servolist, anglelist, speedlist=[1, 1, 1, 1, 1]):
        anglelist = self.MapAngle(anglelist)
        self.UnlockState()
        for index in range(len(servolist)):
            self._Servo(servolist[index], anglelist[index], speedlist[index])
        result = self.LockState()
        return result

    def GenerateAngle(self, a, b, c):
        if len(self.CorList) == 100:
            self.CorList = self.CorList[-1]
        self.CorList.append([a, b, c])
        self.distance = (a**2 + b**2 + c**2) ** 0.5
        self.radians = math.degrees(math.atan(b / a))
        if a > 0 and b > 0:
            pass
        if a < 0 and b > 0:
            self.radians += 180
        if a > 0 and b < 0:
            self.radians *= -1
        if a < 0 and b < 0:
            self.radians -= 180
        if (self.minium <= self.distance <= self.maxium) == False:
            print("Operation can't be done")
            return 0
        else:
            self.radians2 = math.acos(
                (self.len1**2 + self.len2**2 - self.distance**2)
                / (2 * self.len1 * self.len2)
            )
            # print((self.len1 ** 2 + self.len2 ** 2 - self.distance ** 2) / (2 * self.len1 * self.len2))
            self.radians2 = math.degrees(self.radians2)
            temp = math.degrees(math.atan(c / (a**2 + b**2) ** 0.5))
            self.radians1 = math.acos(
                (self.distance**2 + self.len1**2 - self.len1**2)
                / (2 * self.len1 * self.distance)
            )
            self.radians1 = math.degrees(self.radians1) + temp
            if self.radians1 < 0:
                print("Operation can't be done")
                return 0
        return [self.radians1, self.radians2]
            print("底座旋转角为：", self.radians)
            print("第一关节与水平面夹角为：", self.radians1)
            print("第二关节与第一关节夹角为：", self.radians2)

    def EqualSplit(self, start, end, gap):
        temp = (end - start) / gap
        templist = [start]
        for index in range(1, gap + 1):
            templist.append(temp * index)
        return tempilst
    def MoveIn_Line(self, length, headto = "x"):
        Last = self.CorList[-1]
        MoveList = self.EqualSplit(Last[ord(headto) - 120], Last[ord(headto) - 120] + length)
        for element in MoveList:
            Last[ord(headto)] = element
            self.GenerateAngle(Last[0], Last[1], Last[2])
            

    def Move_To(self, cor, speed):
        pass

    def MapAngle(self, origin):
        A1 = origin[0] - 93
        A2 = origin[1] - 203
        A3 = 120 - origin[2]
        A4 = origin[3]
        A5 = origin[4]
        return [A1, A2, A3, A4, A5]



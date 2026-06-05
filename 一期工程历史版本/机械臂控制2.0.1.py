from machine import Pin, PWM
import time
import _thread


class ServoContorl:
    def __init__(self, M1P, M2P, M3P, GP, SP):
        self.State = False
        self.M1 = PWM(Pin(M1P), freq=50, duty=0)
        self.M2 = PWM(Pin(M2P), freq=50, duty=0)
        self.M3 = PWM(Pin(M3P), freq=50, duty=0)
        self.G = PWM(Pin(GP), freq=50, duty=0)
        self.S = PWM(Pin(SP), freq=50, duty=0)
        self.ServoList = [self.M1, self.M2, self.M3, self.G, self.S]
        self.M1List = [-13]
        self.M2List = [87]
        self.M3List = [-34]
        self.GList = [15]
        self.SList = [23]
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
    def MoveServo(self, servo, angle, speed=1):
        self._Servo(servo, angle, speed)
        return 0

    def MoveServoGroup(self, servolist, anglelist, speedlist=[1, 1, 1, 1, 1]):
        for index in range(len(servolist)):
            self._Servo(servolist[index], anglelist[index], speedlist[index])
        return 0


M = ServoContorl(14, 25, 26, 33, 12)
M.MoveServoGroup([3], [-35])



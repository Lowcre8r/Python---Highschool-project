import math


class Vector:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

    def add(self, v2):
        return Vector(self.x + v2.x, self.y + v2.y)

    def sub(self, v2):
        return Vector(self.x - v2.x, self.y - v2.y)

    def mul(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    def setX(self, x):
        self.x = x

    def setY(self, y):
        self.y = y

    def getLength(self):
        return math.sqrt(self.x ** 2 + self.y ** 2)

    def getSqrLength(self):
        return self.x ** 2 + self.y ** 2

    def setLength(self, length):
        current_length = self.getLength()
        if current_length == 0:
            return Vector(0, 1)
        scalar = length / current_length
        return Vector(self.x * scalar, self.y * scalar)

    def normalize(self):
        return self.setLength(1)

    def clamp(self, max_len, min_len=0):
        length = self.getLength()
        if length > max_len:
            return self.setLength(max_len)
        elif length < min_len:
            return self.setLength(min_len)
        else:
            return self

    def __str__(self):
        return f"x: {self.x} y: {self.y}"
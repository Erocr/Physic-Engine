from vec import *
import pygame as pg
from math import pi


class Hitbox:
    """ mass = -1 means that it is fix """
    def __init__(self):
        self.force = Vec(0, 0)
        self.angular_force = 0
        self.speed = Vec(0, 0)
        self.angular_speed = 0
        self.mass = 1
        self.inertia = 1  # The mass for the rotation

    def get_center(self) -> Vec:
        pass

    def move(self, v):
        pass

    def rotate(self, angle):
        pass

    def add_force(self, force):
        self.force += force

    def add_angular_force(self, angular_force):
        self.angular_force += angular_force

    def impulse(self, moment):
        if self.mass > 0:
            self.speed += moment / self.mass

    def angular_impulse(self, rotation_speed):
        if self.inertia > 0:
            self.angular_speed += rotation_speed / self.inertia

    def step(self):
        if self.mass > 0:
            self.speed += self.force / self.mass
        if self.inertia > 0:
            self.angular_speed += self.angular_force / self.inertia
        self.move(self.speed)
        self.rotate(self.angular_speed)
        self.force = Vec(0, 0)
        self.angular_force = 0

    def draw(self, screen):
        pass


class CircularHitbox(Hitbox):
    def __init__(self, pos, radius):
        super().__init__()
        self.pos = pos
        self.radius = radius
        self.mass = self.radius * self.radius * pi
        self.inertia = 0.5 * self.mass * self.radius**2

    def get_center(self):
        return self.pos

    def move(self, v):
        self.pos += v

    def draw(self, screen):
        pg.draw.circle(screen, (255, 255, 255), self.pos.get(), self.radius)


class BoxHitbox(Hitbox):
    def __init__(self, pos: Vec, size: Vec, angle):
        super().__init__()
        self.pos = pos + size.rotate(angle)/2
        self.size = size
        self.angle = angle
        self.mass = size.x * size.y
        self.inertia = 1/12 * self.mass * (self.size.y**2 + self.size.x**2)

    def move(self, v):
        self.pos += v

    def rotate(self, angle):
        self.angle += angle

    def get_points(self):
        return [self.pos - self.size.rotate(self.angle)/2,
                self.pos + (self.size*Vec(1, -1)).rotate(self.angle)/2,
                self.pos + self.size.rotate(self.angle)/2,
                self.pos + (self.size*Vec(-1, 1)).rotate(self.angle)/2]

    def get_center(self):
        return self.pos + self.size.rotate(self.angle)/2

    def draw(self, screen):
        p1, p2, p3, p4 = self.get_points()
        pg.draw.polygon(screen, (255, 255, 255), (p1.get(), p2.get(), p3.get(), p4.get()))


class PolygonHitbox(Hitbox):
    def __init__(self, points):
        super().__init__()
        center = Vec(0, 0)
        for point in points:
            center += point
        center /= len(points)
        self.pos = center
        self.points = [point - center for point in points]

    def move(self, v):
        self.pos += v

    def get_points(self):
        return [point + self.pos for point in self.points]

    def get_center(self):
        return self.pos

    def rotate(self, angle):
        for i in range(len(self.points)):
            self.points[i] = self.points[i].rotate(angle)

    def draw(self, screen):
        points = [(self.pos + point).get() for point in self.points]
        pg.draw.polygon(screen, (255, 255, 255), points)
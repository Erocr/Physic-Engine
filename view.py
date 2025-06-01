import pygame as pg
from vec import *


class View:
    SCREEN_SIZE = Vec(1000, 700)

    def __init__(self):
        self.screen = pg.display.set_mode(self.SCREEN_SIZE.get())
        self.collision_points = []

    def __del__(self):
        pg.quit()

    def draw_hitboxes(self, hitboxes):
        for hitbox in hitboxes:
            hitbox.draw(self.screen)
        for cp in self.collision_points:
            pg.draw.circle(self.screen, (255, 0, 0), cp.get(), 5)
        self.collision_points = []

    def finalize(self):
        pg.display.flip()
        self.screen.fill((0, 0, 0))

    def coll_point(self, cp):
        self.collision_points.append(cp)


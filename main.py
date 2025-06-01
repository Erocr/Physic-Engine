from inputs import *
from view import *
from physicsEngine import *
import time
import random
from math import pi

view = View()
inputs = Inputs()
physics = PhysicsEngine()
player = BoxHitbox(Vec(400, 400), Vec(20, 20), 0.1)
# c = Vec(40, 40)
#player = PolygonHitbox([c + Vec(0, 15),
#                        c + Vec(10, 0),
#                        c + Vec(-10, 0)])
physics.add_hitbox(player)



for i in range(0):
    physics.add_hitbox(CircularHitbox(Vec(random.randint(0, view.SCREEN_SIZE.x),
                                          random.randint(0, view.SCREEN_SIZE.y)),
                                      random.randint(10, 40)))

for i in range(0):
    physics.add_hitbox(BoxHitbox(Vec(random.randint(0, view.SCREEN_SIZE.x),
                                     random.randint(0, view.SCREEN_SIZE.y)),
                                 Vec(random.randint(10, 40),
                                     random.randint(10, 40)),
                                 random.random()*pi/2))

for i in range(0):
    c = Vec(random.randint(0, view.SCREEN_SIZE.x), random.randint(0, view.SCREEN_SIZE.y))
    physics.add_hitbox(PolygonHitbox([
        c + Vec(0, 15),
        c + Vec(10, 0),
        c + Vec(-10, 0)
    ]))

b = BoxHitbox(Vec(100, 100), Vec(800, 20), 0)
b.mass = -1
physics.add_hitbox(b)
b = BoxHitbox(Vec(100, 200), Vec(20, 400), 0)
b.mass = -1
physics.add_hitbox(b)
b = BoxHitbox(Vec(100, 600), Vec(800, 20), 0)
b.mass = -1
physics.add_hitbox(b)
b = BoxHitbox(Vec(900, 100), Vec(20, 520), 0)
b.mass = -1
physics.add_hitbox(b)

fps = 30

while not inputs.quit:
    start = time.time()
    inputs.watch_inputs()
    if inputs.holding(pg.K_z):
        player.add_force(Vec(0, -0.5) * player.mass)
    if inputs.holding(pg.K_s):
        player.add_force(Vec(0, 0.5) * player.mass)
    if inputs.holding(pg.K_d):
        player.add_force(Vec(0.5, 0) * player.mass)
    if inputs.holding(pg.K_q):
        player.add_force(Vec(-0.5, 0) * player.mass)

    physics.step(view)

    view.draw_hitboxes(physics.movables + physics.fixes)
    view.finalize()
    t = 1 / fps - time.time() + start
    if t > 0:
        time.sleep(t)

from hitbox import *


class CollisionMixin:
    def circle_circle_collision(self, circle1: CircularHitbox, circle2: CircularHitbox):
        d = circle1.radius + circle2.radius - dist(circle1.pos, circle2.pos)
        if d <= 0:
            return None
        else:
            v = (circle2.pos - circle1.pos).normalize()
            return self.final_vectors(-v, d, circle1, circle2)

    def _sided_circle_collision(self, sided, circle):
        points = sided.get_points()
        points.append(points[0])
        min_d = circle.radius
        min_p = None
        for i in range(1, len(points)):
            d = point_line_dist(circle.pos, points[i - 1], points[i])
            if d < min_d:
                min_d = d
                min_p = point_line_nearer(circle.pos, points[i - 1], points[i])
        d = circle.radius - min_d
        if d <= 0:
            return
        else:
            v = (circle.pos - min_p).normalize()
            return self.final_vectors(-v, d, sided, circle)

    def box_circle_collision(self, box: BoxHitbox, circle: CircularHitbox):
        return self._sided_circle_collision(box, circle)

    def polygon_circle_collision(self, polygon, circle):
        return self._sided_circle_collision(polygon, circle)

    def _sat(self, sided1, sided2, axis):
        min_d = None
        min_axis = None
        for ax in axis:
            min1, max1 = None, None
            min2, max2 = None, None
            for point in sided1.get_points():
                p = project(ax, point)
                if min1 is None or p < min1:
                    min1 = p
                if max1 is None or p > max1:
                    max1 = p
            for point in sided2.get_points():
                p = project(ax, point)
                if min2 is None or p < min2:
                    min2 = p
                if max2 is None or p > max2:
                    max2 = p
            if min2 < max1 and max2 > min1:
                d1 = -max1 + min2
                d2 = max2 - min1
                if abs(d1) > abs(d2):
                    d = d2
                else:
                    d = d1
                if min_d is None or abs(d) < abs(min_d):
                    min_d = d
                    min_axis = ax
            else:
                return
        return self.final_vectors(min_axis, min_d, sided1, sided2)

    def box_box_collision(self, box1, box2):
        axis = (Vec(1, 0).rotate(box1.angle), Vec(0, 1).rotate(box1.angle),
                Vec(1, 0).rotate(box2.angle), Vec(0, 1).rotate(box2.angle))
        return self._sat(box1, box2, axis)

    def polygon_box_collision(self, polygon, box):
        axis = [Vec(1, 0).rotate(box.angle), Vec(0, 1).rotate(box.angle)]
        points = polygon.get_points()
        for i in range(len(points)):
            axis.append((points[i] - points[i-1]).normalize())
        return self._sat(polygon, box, axis)

    def polygon_polygon_collision(self, poly1, poly2):
        axis = []
        for poly in (poly1, poly2):
            points = poly.get_points()
            for i in range(len(points)):
                axis.append((points[i] - points[i - 1]).normalize())
        return self._sat(poly1, poly2, axis)

    def final_vectors(self, v, d, h1, h2):
        if h1.mass <= 0:
            m1_ = 0
            m2_ = 1
        elif h2.mass <= 0:
            m1_ = 1
            m2_ = 0
        else:
            m_tot = h1.mass + h2.mass
            m1_ = h2.mass / m_tot
            m2_ = h1.mass / m_tot
        return v * d * m1_, -v * d * m2_


class PhysicsEngine(CollisionMixin):
    def __init__(self):
        self.movables = []
        self.fixes = []
        self.restitution = 0.7

    def add_hitbox(self, hitbox: Hitbox):
        if hitbox.mass > 0:
            self.movables.append(hitbox)
        else:
            self.fixes.append(hitbox)

    def add_movable(self, hitbox: Hitbox):
        assert hitbox.mass > 0
        self.movables.append(hitbox)

    def add_fix(self, hitbox: Hitbox):
        hitbox.mass = 0
        self.fixes.append(hitbox)

    def step(self):
        for hitbox in self.movables:
            hitbox.step()
        self.resolve_collision()

    def resolve_collision(self):
        for i1 in range(len(self.movables)):
            for i2 in range(i1 + 1, len(self.movables) + len(self.fixes)):
                h1 = self.movables[i1]
                if i2 < len(self.movables):
                    h2 = self.movables[i2]
                else:
                    h2 = self.fixes[i2 - len(self.movables)]
                collision = self.dispatch_collision_by_type(h1, h2)
                if collision is not None:
                    n = collision[0]
                    v = h1.speed - h2.speed
                    self._collision_impulses(h1, h2, n, v)
                    h1.move(collision[0])
                    h2.move(collision[1])

    def _collision_impulses(self, h1, h2, n, v):
        """ We suppose that h1 and h2 are not fix at the same time """
        if h1.mass <= 0:
            j = -(1 + self.restitution) * dot(v, n)
            j /= dot(n, n) * (1 / h2.mass)
            h2.impulse(-n * j)
        elif h2.mass <= 0:
            j = -(1 + self.restitution) * dot(v, n)
            j /= dot(n, n) * (1 / h1.mass)
            h1.impulse(n * j)
        else:
            j = -(1 + self.restitution) * dot(v, n)
            j /= dot(n, n) * (1 / h1.mass + 1 / h2.mass)
            h1.impulse(n * j)
            h2.impulse(-n * j)

    def dispatch_collision_by_type(self, h1, h2):
        if isinstance(h1, CircularHitbox) and isinstance(h2, CircularHitbox):
            return self.circle_circle_collision(h1, h2)
        elif isinstance(h1, BoxHitbox) and isinstance(h2, CircularHitbox):
            return self.box_circle_collision(h1, h2)
        elif isinstance(h1, CircularHitbox) and isinstance(h2, BoxHitbox):
            res = self.box_circle_collision(h2, h1)
            if res is not None:
                return res[1], res[0]
        elif isinstance(h1, BoxHitbox) and isinstance(h2, BoxHitbox):
            return self.box_box_collision(h1, h2)
        elif isinstance(h1, PolygonHitbox) and isinstance(h2, CircularHitbox):
            return self.polygon_circle_collision(h1, h2)
        elif isinstance(h1, CircularHitbox) and isinstance(h2, PolygonHitbox):
            res = self.polygon_circle_collision(h2, h1)
            if res is not None:
                return res[1], res[0]
        elif isinstance(h1, PolygonHitbox) and isinstance(h2, BoxHitbox):
            return self.polygon_box_collision(h1, h2)
        elif isinstance(h1, BoxHitbox) and isinstance(h2, PolygonHitbox):
            res = self.polygon_box_collision(h2, h1)
            if res is not None:
                return res[1], res[0]
        elif isinstance(h1, PolygonHitbox) and isinstance(h2, PolygonHitbox):
            return self.polygon_polygon_collision(h1, h2)

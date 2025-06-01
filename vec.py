from math import sqrt, sin, cos


class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    """ Opérations                                                """

    def __add__(self, other):
        return Vec(self.x + other.x, self.y + other.y)

    def __neg__(self):
        return Vec(-self.x, -self.y)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        if isinstance(other, Vec):
            return Vec(self.x * other.x, self.y * other.y)
        return Vec(self.x * other, self.y * other)

    def __rmul__(self, other):
        return self * other

    def __truediv__(self, other):
        return self * (1/other)

    def __floordiv__(self, other):
        return Vec(self.x // other, self.y // other)

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def abs(self):
        return Vec(abs(self.x), abs(self.y))

    def norme(self):
        return sqrt(dot(self, self))

    def normalize(self):
        return self / self.norme()

    def normalize_safe(self):
        n = self.norme()
        if n == 0:
            return Vec(0, 0)
        else:
            return self / n

    """ syntactic sugar                                           """

    def __call__(self, *args, **kwargs):
        return self.x, self.y

    def copy(self):
        return self * 1

    def only_x(self):
        return Vec(self.x, 0)

    def only_y(self):
        return Vec(0, self.y)

    def __hash__(self):
        return hash(self())

    def __str__(self):
        return f"({self.x}, {self.y})"

    def get(self):
        return self.x, self.y

    """ Rotations                                                 """

    def rotate90clockwise(self):
        return Vec(self.y, -self.x)

    def rotate90anticlockwise(self):
        return Vec(-self.y, self.x)

    def rotate90(self, nb_times=1, center=None):
        if center is None: center = Vec(0, 0)
        if nb_times % 4 == 0:
            return (self - center).copy() + center
        elif nb_times % 4 == 1:
            return (self - center).rotate90anticlockwise() + center
        elif nb_times % 4 == 2:
            return -(self - center) + center
        elif nb_times % 4 == 3:
            return (self - center).rotate90clockwise() + center

    def rotate(self, angle):
        return Vec(self.x * cos(angle) - self.y * sin(angle),
                   self.x * sin(angle) + self.y * cos(angle))


def dot(v1, v2):
    return v1.x*v2.x + v1.y*v2.y


def cross(v1, v2):
    return v1.x * v2.y - v1.y * v2.x


def dist(v1, v2):
    return (v1 - v2).norme()


def point_line_dist(p: Vec, l1: Vec, l2: Vec):
    """ The line is the segment between l1 and l2 """
    discr = dot(l2 - l1, p - l1)
    if discr < 0:
        return dist(p, l1)
    elif discr > dist(l1, l2)**2:
        return dist(p, l2)
    else:
        f = 1/dist(l1, l2)
        v1 = p - l1
        v2 = l2 - l1
        return abs(f * (v1.x * v2.y - v2.x * v1.y))


def point_line_nearer(p: Vec, l1: Vec, l2: Vec):
    """ The line is the segment between l1 and l2 """
    discr = dot(l2 - l1, p - l1)
    if discr < 0:
        return l1
    elif discr > dist(l1, l2)**2:
        return l2
    else:
        return l1 + (l2 - l1) / dist(l1, l2)**2 * discr


def project(axis: Vec, p: Vec) -> int:
    """ It will project on the line passing by the vector (0,0) and with the direction vector `axis`
    The real projected point is axis.normalize() * result
    """
    return dot(p, axis.normalize())


from dataclasses import dataclass
from math import exp, hypot


@dataclass
class BallRoll:
    x: float
    y: float
    vx: float
    vy: float

    @property
    def speed(self):
        return hypot(self.vx, self.vy)

    def advance(self, delta, bounds):
        left, top, right, bottom = bounds
        x = self.x + self.vx * delta
        y = self.y + self.vy * delta
        if x < left or x > right:
            self.vx *= -.77
        if y < top or y > bottom:
            self.vy *= -.77
        self.x = max(left, min(x, right))
        self.y = max(top, min(y, bottom))
        friction = exp(-1.15 * delta)
        self.vx *= friction
        self.vy *= friction
        if self.speed < 16:
            self.vx = self.vy = 0

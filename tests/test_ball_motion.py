import unittest

from moru.ball_motion import BallRoll


class BallRollTests(unittest.TestCase):
    def test_ball_slows_and_stops(self):
        ball = BallRoll(10, 10, 200, 0)
        for _ in range(200):
            ball.advance(.02, (0, 0, 500, 500))
        self.assertEqual(ball.speed, 0)
        self.assertGreater(ball.x, 10)

    def test_ball_reverses_at_both_edges(self):
        ball = BallRoll(99, 1, 150, -120)
        ball.advance(.02, (0, 0, 100, 100))
        self.assertEqual((ball.x, ball.y), (100, 0))
        self.assertLess(ball.vx, 0)
        self.assertGreater(ball.vy, 0)

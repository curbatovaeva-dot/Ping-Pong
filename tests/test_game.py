import unittest
from game.entities import Ball

class TestGame(unittest.TestCase):
    def test_ball_move(self):
        # Создаем мяч в координатах 100, 100
        ball = Ball(100, 100, 15)
        ball.speed_x = 5
        ball.speed_y = 5
        
        # Двигаем его
        ball.move()
        
        # Проверяем, что координаты изменились правильно
        self.assertEqual(ball.x, 105)
        self.assertEqual(ball.y, 105)

if __name__ == '__main__':
    unittest.main()
import unittest
from game.entities import Ball

class TestGame(unittest.TestCase):
    """Тесты для проверки базовой логики игры"""
    def test_ball_move(self):
        """Проверяет, что мяч движется в правильном направлении"""
        ball = Ball(100, 100, 15)
        
        # Запоминаем его текущую позицию (она будет 85 из-за вычитания радиуса)
        start_x = ball.x
        start_y = ball.y
        
        # Задаем скорость
        ball.speed_x = 5
        ball.speed_y = 5
        
        # Двигаем его
        ball.move()
        
        # Проверяем, что координаты изменились ровно на скорость (на 5)
        self.assertEqual(ball.x, start_x + 5)
        self.assertEqual(ball.y, start_y + 5)

if __name__ == '__main__':
    unittest.main()
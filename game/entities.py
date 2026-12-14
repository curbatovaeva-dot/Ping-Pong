import pygame
import random

class GameObject:
    """Базовый класс для всех игровых объектов, задает координаты и размеры"""
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def get_rect(self):
        """Возвращает прямоугольник объекта для проверки коллизий"""
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Ball(GameObject):
    """Класс мяча, отвечает за движение и отрисовку"""
    def __init__(self, x, y, radius):
        super().__init__(x - radius, y - radius, radius * 2, radius * 2)
        self.radius = radius
        self.speed_x = 8 * random.choice((1, -1))
        self.speed_y = 8 * random.choice((1, -1))

    def move(self):
        """Двигает мяч согласно его скорости"""
        self.x += self.speed_x
        self.y += self.speed_y

    def draw(self, screen):
        center_x = int(self.x + self.radius)
        center_y = int(self.y + self.radius)
        pygame.draw.circle(screen, (200, 200, 200), (center_x, center_y), self.radius)
        pygame.draw.circle(screen, (200, 200, 200), (center_x - 10, center_y - 12), 7)
        pygame.draw.circle(screen, (200, 200, 200), (center_x + 10, center_y - 12), 7)
        pygame.draw.circle(screen, (255, 150, 150), (center_x - 10, center_y - 12), 4)
        pygame.draw.circle(screen, (255, 150, 150), (center_x + 10, center_y - 12), 4)
        pygame.draw.circle(screen, (0, 0, 0), (center_x - 5, center_y - 2), 2)
        pygame.draw.circle(screen, (0, 0, 0), (center_x + 5, center_y - 2), 2)

# --- КЛАСС ЛАПКИ ---
class Paw(GameObject):
    """Класс лапки, которой игрок отбивает мяч"""
    def __init__(self, x, y, image=None):
        super().__init__(x, y, 100, 100)
        self.image = image

    def draw(self, screen):
        """Отрисовывает лапку на экране (или заглушку, если картинки нет)"""
        if self.image:
            screen.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(screen, (255, 150, 150), (self.x, self.y, self.width, self.height))
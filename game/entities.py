import pygame
import random

# --- БАЗОВЫЙ КЛАСС (НАСЛЕДОВАНИЕ) ---
class GameObject:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

# --- КЛАСС МЯЧА ---
class Ball(GameObject):
    def __init__(self, x, y, radius):
        super().__init__(x - radius, y - radius, radius * 2, radius * 2)
        self.radius = radius
        self.speed_x = 8 * random.choice((1, -1))
        self.speed_y = 8 * random.choice((1, -1))

    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y

    def draw(self, screen):
        center_x = int(self.x + self.radius)
        center_y = int(self.y + self.radius)
        pygame.draw.circle(screen, (200, 200, 200), (center_x, center_y), self.radius)

# --- КЛАСС ЛАПКИ ---
class Paw(GameObject):
    def __init__(self, x, y, image=None):
        super().__init__(x, y, 100, 100)
        self.image = image

    def draw(self, screen):
        if self.image:
            screen.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(screen, (255, 150, 150), (self.x, self.y, self.width, self.height))
import pygame
import sys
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


# --- ГЛАВНЫЙ КЛАСС ИГРЫ ---
class CatPong:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1200, 800))
        pygame.display.set_caption("Милый Пинг-Понг")
        self.clock = pygame.time.Clock()
        self.ball = Ball(600, 400, 15)

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.ball.move()
            self.screen.fill((30, 30, 50))
            self.ball.draw(self.screen)

            pygame.display.flip()
            self.clock.tick(60)


if __name__ == "__main__":
    game = CatPong()
    game.run()
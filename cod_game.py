import pygame
import sys
import random
import os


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
            # Заглушка, если нет картинки
            pygame.draw.rect(screen, (255, 150, 150), (self.x, self.y, self.width, self.height))


# --- ГЛАВНЫЙ КЛАСС ИГРЫ ---
class CatPong:
    def __init__(self):
        pygame.init()
        self.config = {
            "width": 1200, "height": 800, "fps": 60,
            "text_color": (255, 255, 255)
        }

        self.screen = pygame.display.set_mode((self.config["width"], self.config["height"]))
        pygame.display.set_caption("Милый Пинг-Понг")

        self.set_icon()
        self.clock = pygame.time.Clock()

        # --- ЗАГРУЗКА КАРТИНОК ---
        self.bg_img = self.load_image("bg.png", (self.config["width"], self.config["height"]))
        
        # ГРАНИЦЫ ИГРОВОГО ПОЛЯ
        self.table_rect = pygame.Rect(210, 185, 780, 430)

        # Загружаем картинку лапки (если файла нет, будет заглушка)
        self.paw_left_img = self.load_image("paw.png", (100, 100))

        # Создаем лапки
        self.paw_left = Paw(self.table_rect.left + 10, self.table_rect.centery - 50, self.paw_left_img)
        self.paw_right = Paw(self.table_rect.right - 110, self.table_rect.centery - 50)
        
        # Мяч теперь появляется в центре стола, а не в центре экрана
        self.ball = Ball(self.table_rect.centerx, self.table_rect.centery, 15)

    def set_icon(self):
        if os.path.exists("icon.png"):
            try:
                img = pygame.image.load("icon.png").convert_alpha()
                rect = img.get_bounding_rect()
                pygame.display.set_icon(img.subsurface(rect))
            except Exception as e:
                print(f"Ошибка иконки: {e}")

    def load_image(self, filename, size):
        if os.path.exists(filename):
            try:
                img = pygame.image.load(filename).convert_alpha()
                return pygame.transform.smoothscale(img, size)
            except Exception as e:
                print(f"Ошибка загрузки {filename}: {e}")
        return None

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.ball.move()

            if self.bg_img:
                self.screen.blit(self.bg_img, (0, 0))
            else:
                self.screen.fill((30, 30, 50))

            self.ball.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(self.config["fps"])


if __name__ == "__main__":
    game = CatPong()
    game.run()
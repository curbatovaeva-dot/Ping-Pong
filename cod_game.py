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
        self.paw_left_img = self.load_image("paw.png", (100, 100))
        if self.paw_left_img:
            self.paw_left_img = self.remove_white_bg(self.paw_left_img)

        self.paw_right_img = self.load_image("paw1.png", (100, 100))
        if self.paw_right_img:
            self.paw_right_img = self.remove_white_bg(self.paw_right_img)

        self.paw_left = Paw(self.table_rect.left + 10, self.table_rect.centery - 50, self.paw_left_img)
        self.paw_right = Paw(self.table_rect.right - 110, self.table_rect.centery - 50, self.paw_right_img)
        
        # Мяч теперь появляется в центре стола, а не в центре экрана
        self.ball = Ball(self.table_rect.centerx, self.table_rect.centery, 15)

        # Счет и режим игры
        self.score_left = 0
        self.score_right = 0
        self.game_mode = "ai"  # По умолчанию играем с ИИ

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

    def remove_grey_bg(self, image):
        if not image: return None
        surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        surface.blit(image, (0, 0))
        for x in range(surface.get_width()):
            for y in range(surface.get_height()):
                r, g, b, a = surface.get_at((x, y))
                if abs(r - g) < 15 and abs(g - b) < 15 and 180 < r < 230:
                    surface.set_at((x, y), (0, 0, 0, 0))
        return surface

    def remove_white_bg(self, image):
        if not image: return None
        surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        surface.blit(image, (0, 0))
        for x in range(surface.get_width()):
            for y in range(surface.get_height()):
                r, g, b, a = surface.get_at((x, y))
                if r > 240 and g > 240 and b > 240:
                    surface.set_at((x, y), (0, 0, 0, 0))
        return surface

    def reset_ball(self):
        self.ball.x = self.table_rect.centerx - self.ball.radius
        self.ball.y = self.table_rect.centery - self.ball.radius
        self.ball.speed_x = 8 * random.choice((1, -1))
        self.ball.speed_y = 8 * random.choice((1, -1))

    def check_highscore(self):
        pass
    
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.ball.move()

            # Отскоки мяча от стен
            if self.ball.y <= self.table_rect.top:
                self.ball.y = self.table_rect.top
                self.ball.speed_y *= -1
            elif self.ball.y + self.ball.height >= self.table_rect.bottom:
                self.ball.y = self.table_rect.bottom - self.ball.height - 2
                self.ball.speed_y *= -1

            keys = pygame.key.get_pressed()

            # Управление левой лапкой (W / S)
            if keys[pygame.K_w] and self.paw_left.y > self.table_rect.top:
                self.paw_left.y -= 14
            if keys[pygame.K_s] and self.paw_left.y < self.table_rect.bottom - self.paw_left.height:
                self.paw_left.y += 14

            # Управление правой лапкой
            if self.game_mode == "pvp":
                # Если играем вдвоем - управление стрелочками
                if keys[pygame.K_UP] and self.paw_right.y > self.table_rect.top:
                    self.paw_right.y -= 14
                if keys[pygame.K_DOWN] and self.paw_right.y < self.table_rect.bottom - self.paw_right.height:
                    self.paw_right.y += 14
            else:
            # Если играем с ИИ - лапка сама тянется к мячу
                if self.ball.speed_x > 0: # ИИ двигается только когда мяч летит в его сторону
                    if self.paw_right.y + 50 < self.ball.y + self.ball.radius:
                        self.paw_right.y += 12
                    elif self.paw_right.y + 50 > self.ball.y + self.ball.radius:
                        self.paw_right.y -= 12
                
                # Чтобы ИИ не вылетал за пределы стола
                self.paw_right.y = max(self.table_rect.top, 
                                       min(self.paw_right.y, self.table_rect.bottom - self.paw_right.height))

            # Отскок мяча от лапок
            if self.ball.speed_x < 0 and self.ball.get_rect().colliderect(self.paw_left.get_rect()):
                self.ball.speed_x *= -1
                self.ball.x = self.paw_left.x + self.paw_left.width
            elif self.ball.speed_x > 0 and self.ball.get_rect().colliderect(self.paw_right.get_rect()):
                self.ball.speed_x *= -1
                self.ball.x = self.paw_right.x - self.ball.width

            # Логика голов
            if self.ball.x < self.table_rect.left:
                self.score_right += 1
                self.reset_ball()
            elif self.ball.x > self.table_rect.right:
                self.score_left += 1
                self.reset_ball()

            # Отрисовка (твой старый код + вывод счета)
            if self.bg_img:
                self.screen.blit(self.bg_img, (0, 0))
            else:
                self.screen.fill((30, 30, 50))

            self.paw_left.draw(self.screen)
            self.paw_right.draw(self.screen)
            self.ball.draw(self.screen)

            # Вывод счета на экран (пока просто белым текстом по центру сверху)
            font = pygame.font.SysFont("arial", 60, bold=True)
            score_text = font.render(f"{self.score_left}  :  {self.score_right}", True, (255, 255, 255))
            self.screen.blit(score_text, (self.config["width"] // 2 - score_text.get_width() // 2, 30))

            pygame.display.flip()
            self.clock.tick(self.config["fps"])


if __name__ == "__main__":
    game = CatPong()
    game.run()
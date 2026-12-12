import pygame
import sys
import os
import random
from .entities import Ball, Paw


class CatPong:
    """Главный класс игры, управляющий состояниями, графикой и логикой."""

    def __init__(self, player_name="Игрок", difficulty="normal"):
        """Инициализация игры, загрузка ресурсов и настройка экрана."""
        pygame.init()
        self.player_name = player_name
        
        # --- НОВОЕ: Настройка сложности ---
        self.difficulty = difficulty
        if self.difficulty == "easy":
            self.ball_speed = 5
        elif self.difficulty == "hard":
            self.ball_speed = 12
        else:
            self.ball_speed = 8  # normal
        
        self.config = {
            "width": 1200, "height": 800, "fps": 60,
            "text_color": (255, 255, 255)
        }

        self.screen = pygame.display.set_mode((self.config["width"], self.config["height"]))
        pygame.display.set_caption("Милый Пинг-Понг")

        self.set_icon()
        self.clock = pygame.time.Clock()

        # Шрифты
        self.font_large = pygame.font.SysFont("arial", 60, bold=True)
        self.font_mid = pygame.font.SysFont("arial", 40, bold=True)
        self.font_score = pygame.font.SysFont("arial", 100, bold=True)
        self.font_small = pygame.font.SysFont("arial", 30, bold=True)

        # Рекорды
        self.highscore_file = "highscore.txt"
        self.highscore = self.load_highscore()

        # --- ЗАГРУЗКА КАРТИНОК ---
        self.bg_img = self.load_image("bg.png", (self.config["width"], self.config["height"]))
        self.menu_table_img = self.load_image("table1.png", (800, 450))
        self.game_table_img = self.load_image("table.png", (900, 700))

        self.cat_left_img = self.load_image("cat_left.png", (350, 350))
        self.cat_right_img = self.load_image("cat_right.png", (350, 350))
        if self.cat_right_img:
            self.cat_right_img = self.remove_grey_bg(self.cat_right_img)

        self.paw_left_img = self.load_image("paw.png", (100, 100))
        if self.paw_left_img:
            self.paw_left_img = self.remove_white_bg(self.paw_left_img)

        self.paw_right_img = self.load_image("paw1.png", (100, 100))
        if self.paw_right_img:
            self.paw_right_img = self.remove_white_bg(self.paw_right_img)

        self.state = "game"  # Пока нет меню, игра сразу стартует
        self.game_mode = "ai"

        self.table_rect = pygame.Rect(210, 185, 780, 430)
        self.cat_left_pos = (-50, 250)
        self.cat_right_pos = (900, 250)

        self.reset_game()

    def set_icon(self):
        """Устанавливает иконку окна игры."""
        if os.path.exists("icon.png"):
            try:
                img = pygame.image.load("icon.png").convert_alpha()
                rect = img.get_bounding_rect()
                pygame.display.set_icon(img.subsurface(rect))
            except Exception as e:
                print(f"Ошибка иконки: {e}")

    def load_highscore(self):
        """Загружает рекорд из текстового файла."""
        try:
            with open(self.highscore_file, "r", encoding="utf-8") as f:
                return int(f.read())
        except (FileNotFoundError, ValueError):
            return 0

    def save_highscore(self, score):
        """Сохраняет новый рекорд в файл, если он больше предыдущего."""
        if score > self.highscore:
            self.highscore = score
            try:
                with open(self.highscore_file, "w", encoding="utf-8") as f:
                    f.write(str(self.highscore))
            except Exception as e:
                print(f"Ошибка записи рекорда: {e}")

    def check_highscore(self):
        """Проверяет, побит ли текущий рекорд."""
        if self.score_left > self.highscore:
            self.save_highscore(self.score_left)

    def load_image(self, filename, size):
        """Загружает картинку и масштабирует её под нужный размер."""
        if os.path.exists(filename):
            try:
                img = pygame.image.load(filename).convert_alpha()
                return pygame.transform.smoothscale(img, size)
            except Exception as e:
                print(f"Ошибка загрузки {filename}: {e}")
        return None

    def remove_grey_bg(self, image):
        """Удаляет серый фон с картинки (делает его прозрачным)."""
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
        """Удаляет белый фон с картинки (делает его прозрачным)."""
        if not image: return None
        surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        surface.blit(image, (0, 0))
        for x in range(surface.get_width()):
            for y in range(surface.get_height()):
                r, g, b, a = surface.get_at((x, y))
                if r > 240 and g > 240 and b > 240:
                    surface.set_at((x, y), (0, 0, 0, 0))
        return surface

    def reset_game(self):
        """Сбрасывает игру в начальное состояние (счет, позиции объектов)."""
        self.ball = Ball(self.table_rect.centerx, self.table_rect.centery, 15)
        self.paw_left = Paw(self.table_rect.left + 10, self.table_rect.centery - 50, self.paw_left_img)
        self.paw_right = Paw(self.table_rect.right - 110, self.table_rect.centery - 50, self.paw_right_img)
        self.score_left = 0
        self.score_right = 0

    def reset_ball(self):
        """Возвращает мяч в центр стола и задает случайное направление с учетом сложности."""
        self.ball.x = self.table_rect.centerx - self.ball.radius
        self.ball.y = self.table_rect.centery - self.ball.radius
        
        # Применяем скорость в зависимости от сложности 
        self.ball.speed_x = self.ball_speed * random.choice((1, -1))
        self.ball.speed_y = self.ball_speed * random.choice((1, -1))

    def run(self):
        """Главный игровой цикл (обработка событий, обновление логики, отрисовка)."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.ball.move()

            # Отскоки мяча от верхней и нижней границы
            if self.ball.y <= self.table_rect.top:
                self.ball.y = self.table_rect.top
                self.ball.speed_y *= -1
            elif self.ball.y + self.ball.height >= self.table_rect.bottom:
                self.ball.y = self.table_rect.bottom - self.ball.height - 2
                self.ball.speed_y *= -1

            keys = pygame.key.get_pressed()

            # Управление левой лапкой (W/S)
            if keys[pygame.K_w] and self.paw_left.y > self.table_rect.top:
                self.paw_left.y -= 14
            if keys[pygame.K_s] and self.paw_left.y < self.table_rect.bottom - self.paw_left.height:
                self.paw_left.y += 14

            # Управление правой лапкой (ИИ или игрок)
            if self.game_mode == "pvp":
                if keys[pygame.K_UP] and self.paw_right.y > self.table_rect.top:
                    self.paw_right.y -= 14
                if keys[pygame.K_DOWN] and self.paw_right.y < self.table_rect.bottom - self.paw_right.height:
                    self.paw_right.y += 14
            else:
                if self.ball.speed_x > 0:
                    if self.paw_right.y + 50 < self.ball.y + self.ball.radius:
                        self.paw_right.y += 12
                    elif self.paw_right.y + 50 > self.ball.y + self.ball.radius:
                        self.paw_right.y -= 12
                self.paw_right.y = max(self.table_rect.top, min(self.paw_right.y, self.table_rect.bottom - self.paw_right.height))

            # Отскок мяча от лапок
            if self.ball.speed_x < 0 and self.ball.get_rect().colliderect(self.paw_left.get_rect()):
                self.ball.speed_x *= -1
                self.ball.x = self.paw_left.x + self.paw_left.width
            elif self.ball.speed_x > 0 and self.ball.get_rect().colliderect(self.paw_right.get_rect()):
                self.ball.speed_x *= -1
                self.ball.x = self.paw_right.x - self.ball.width

            # Голы
            if self.ball.x < self.table_rect.left:
                self.score_right += 1
                self.check_highscore()
                self.reset_ball()
            elif self.ball.x > self.table_rect.right:
                self.score_left += 1
                self.check_highscore()
                self.reset_ball()

            # Отрисовка фона
            if self.bg_img:
                self.screen.blit(self.bg_img, (0, 0))
            else:
                self.screen.fill((30, 30, 50))

            # Отрисовка объектов
            self.paw_left.draw(self.screen)
            self.paw_right.draw(self.screen)
            self.ball.draw(self.screen)

            # Отрисовка счета
            score_text = self.font_score.render(f"{self.score_left}  :  {self.score_right}", True, (255, 255, 255))
            shadow_text = self.font_score.render(f"{self.score_left}  :  {self.score_right}", True, (0, 0, 0))
            self.screen.blit(shadow_text, (self.config["width"] // 2 - score_text.get_width() // 2 + 4, 34))
            self.screen.blit(score_text, (self.config["width"] // 2 - score_text.get_width() // 2, 30))

            pygame.display.flip()
            self.clock.tick(self.config["fps"])
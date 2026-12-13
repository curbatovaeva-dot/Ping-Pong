import pygame
import sys
import os
import random
from .entities import Ball, Paw


class CatPong:
    """Главный класс игры, управляющий состояниями, графикой и логикой"""

    def __init__(self, player_name="Игрок", difficulty="normal"):
        """Инициализация игры, загрузка ресурсов и настройка экрана"""
        pygame.init()
        self.player_name = player_name
        self.difficulty = difficulty
        if self.difficulty == "easy": self.ball_speed = 5
        elif self.difficulty == "hard": self.ball_speed = 12
        else: self.ball_speed = 8
        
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

        self.state = "menu"
        self.game_mode = "ai"

        self.table_rect = pygame.Rect(210, 185, 780, 430)
        self.cat_left_pos = (-50, 250)
        self.cat_right_pos = (900, 250)

        self.reset_game()

    def set_icon(self):
        """Устанавливает иконку окна игры"""
        if os.path.exists("icon.png"):
            try:
                img = pygame.image.load("icon.png").convert_alpha()
                rect = img.get_bounding_rect()
                pygame.display.set_icon(img.subsurface(rect))
            except Exception as e:
                print(f"Ошибка иконки: {e}")

    def load_highscore(self):
        """Загружает рекорд из текстового файла"""
        try:
            with open(self.highscore_file, "r", encoding="utf-8") as f:
                return int(f.read())
        except (FileNotFoundError, ValueError):
            return 0

    def save_highscore(self, score):
        """Сохраняет новый рекорд в файл, если он больше предыдущего"""
        if score > self.highscore:
            self.highscore = score
            try:
                with open(self.highscore_file, "w", encoding="utf-8") as f:
                    f.write(str(self.highscore))
            except Exception as e:
                print(f"Ошибка записи рекорда: {e}")

    def check_highscore(self):
        """Проверяет, побит ли текущий рекорд"""
        if self.score_left > self.highscore:
            self.save_highscore(self.score_left)

    def load_image(self, filename, size):
        """Загружает картинку и масштабирует её под нужный размер"""
        if os.path.exists(filename):
            try:
                img = pygame.image.load(filename).convert_alpha()
                return pygame.transform.smoothscale(img, size)
            except Exception as e:
                print(f"Ошибка загрузки {filename}: {e}")
        return None

    def remove_grey_bg(self, image):
        """Удаляет серый фон с картинки (делает его прозрачным)"""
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
        """Удаляет белый фон с картинки (делает его прозрачным)"""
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
        """Сбрасывает игру в начальное состояние (счет, позиции объектов)"""
        self.ball = Ball(self.table_rect.centerx, self.table_rect.centery, 15)
        self.paw_left = Paw(self.table_rect.left + 10, self.table_rect.centery - 50, self.paw_left_img)
        self.paw_right = Paw(self.table_rect.right - 110, self.table_rect.centery - 50, self.paw_right_img)
        self.score_left = 0
        self.score_right = 0

    def reset_ball(self):
        """Возвращает мяч в центр стола и задает случайное направление с учетом сложности"""
        self.ball.x = self.table_rect.centerx - self.ball.radius
        self.ball.y = self.table_rect.centery - self.ball.radius
        
        # Применяем скорость в зависимости от сложности 
        self.ball.speed_x = self.ball_speed * random.choice((1, -1))
        self.ball.speed_y = self.ball_speed * random.choice((1, -1))

    def draw_menu(self): 
        # Временная заглушка: создаем невидимые кнопки на весь экран
        return pygame.Rect(0, 0, self.config["width"], self.config["height"]), pygame.Rect(0, 0, 0, 0)
        
    def draw_game(self): 
        self.btn_pause_rect = pygame.Rect(0, 0, 0, 0)
        self.btn_menu_rect = pygame.Rect(0, 0, 0, 0)
        
    def draw_pause(self): 
        return pygame.Rect(0,0,0,0), pygame.Rect(0,0,0,0)
    
    def run(self):
        """
        Запускает и поддерживает основной цикл игры
        Обрабатывает события мыши, переключает экраны (меню, игра, пауза) 
        и вызывает соответствующие методы отрисовки
        """
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == "menu":
                        btn_ai, btn_pvp = self.draw_menu()
                        if btn_ai.collidepoint(event.pos):
                            self.state = "game"
                            self.game_mode = "ai"
                            self.reset_game()
                        elif btn_pvp.collidepoint(event.pos):
                            self.state = "game"
                            self.game_mode = "pvp"
                            self.reset_game()
                    elif self.state == "game":
                        if self.btn_pause_rect.collidepoint(event.pos):
                            self.state = "pause"
                        elif self.btn_menu_rect.collidepoint(event.pos):
                            self.state = "menu"
                    elif self.state == "pause":
                        btn_resume, btn_menu = self.draw_pause()
                        if btn_resume.collidepoint(event.pos):
                            self.state = "game"
                        elif btn_menu.collidepoint(event.pos):
                            self.state = "menu"

            if self.state == "menu":
                self.draw_menu()
            elif self.state == "pause":
                self.draw_pause()           
            elif self.state == "game":
                self.ball.move()
                if self.ball.y <= self.table_rect.top:
                    self.ball.y = self.table_rect.top
                    self.ball.speed_y *= -1
                elif self.ball.y + self.ball.height >= self.table_rect.bottom:
                    self.ball.y = self.table_rect.bottom - self.ball.height - 2
                    self.ball.speed_y *= -1

                keys = pygame.key.get_pressed()
                if keys[pygame.K_w] and self.paw_left.y > self.table_rect.top:
                    self.paw_left.y -= 14
                if keys[pygame.K_s] and self.paw_left.y < self.table_rect.bottom - self.paw_left.height:
                    self.paw_left.y += 14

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

                if self.ball.speed_x < 0 and self.ball.get_rect().colliderect(self.paw_left.get_rect()):
                    self.ball.speed_x *= -1
                    self.ball.x = self.paw_left.x + self.paw_left.width
                elif self.ball.speed_x > 0 and self.ball.get_rect().colliderect(self.paw_right.get_rect()):
                    self.ball.speed_x *= -1
                    self.ball.x = self.paw_right.x - self.ball.width

                if self.ball.x < self.table_rect.left:
                    self.score_right += 1
                    self.check_highscore()
                    self.reset_ball()
                elif self.ball.x > self.table_rect.right:
                    self.score_left += 1
                    self.check_highscore()
                    self.reset_ball()

                self.draw_game()

            pygame.display.flip()
            self.clock.tick(self.config["fps"])
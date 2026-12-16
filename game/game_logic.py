import pygame
import sys
import os
import random
from .entities import Ball, Paw
import json
import datetime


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
        best_score = max(self.score_left, self.score_right)
        if best_score > self.highscore:
            self.save_highscore(best_score)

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
        """Отрисовывает экран главного меню: фон, стол, заголовок, рекорд и кнопки выбора режима"""
        if self.bg_img: self.screen.blit(self.bg_img, (0, 0))
        if self.menu_table_img:
            rect = self.menu_table_img.get_rect(center=(self.config["width"] // 2, self.config["height"] // 2 + 20))
            self.screen.blit(self.menu_table_img, rect)

        title_bg = pygame.Surface((700, 100), pygame.SRCALPHA)
        title_bg.fill((0, 0, 0, 150))
        self.screen.blit(title_bg, (self.config["width"] // 2 - 350, 30))
        title = self.font_large.render("Милый Пинг-Понг", True, (255, 255, 255))
        self.screen.blit(title, (self.config["width"] // 2 - title.get_width() // 2, 40))

        hs_text = self.font_small.render(f"Лучший счет: {self.highscore}", True, (255, 255, 255))
        self.screen.blit(hs_text, (self.config["width"] // 2 - hs_text.get_width() // 2, 150))

        mouse_pos = pygame.mouse.get_pos()
        btn_ai_rect = pygame.Rect(self.config["width"] // 2 - 200, 600, 400, 60)
        btn_pvp_rect = pygame.Rect(self.config["width"] // 2 - 200, 680, 400, 60)

        color_ai = (255, 200, 50) if btn_ai_rect.collidepoint(mouse_pos) else (255, 170, 0)
        pygame.draw.rect(self.screen, (200, 120, 0), (btn_ai_rect.x + 5, btn_ai_rect.y + 5, 400, 60), border_radius=30)
        pygame.draw.rect(self.screen, color_ai, btn_ai_rect, border_radius=30)
        ai_text = self.font_mid.render("Играть с ИИ", True, (80, 40, 0))
        self.screen.blit(ai_text, (btn_ai_rect.centerx - ai_text.get_width() // 2,
                                   btn_ai_rect.centery - ai_text.get_height() // 2))

        color_pvp = (100, 200, 255) if btn_pvp_rect.collidepoint(mouse_pos) else (50, 150, 255)
        pygame.draw.rect(self.screen, (0, 100, 200), (btn_pvp_rect.x + 5, btn_pvp_rect.y + 5, 400, 60),
                         border_radius=30)
        pygame.draw.rect(self.screen, color_pvp, btn_pvp_rect, border_radius=30)
        pvp_text = self.font_mid.render("Играть с другом", True, (0, 40, 80))
        self.screen.blit(pvp_text, (btn_pvp_rect.centerx - pvp_text.get_width() // 2,
                                    btn_pvp_rect.centery - pvp_text.get_height() // 2))

        return btn_ai_rect, btn_pvp_rect

    def draw_game(self):
        """Отрисовывает игровой процесс: фон, стол, котов, лапки, мяч, счёт и кнопки паузы/меню"""
        if self.bg_img: self.screen.blit(self.bg_img, (0, 0))

        if self.game_table_img:
            table_surf = self.game_table_img.copy()
            table_surf.set_colorkey((0, 0, 0))
            self.screen.blit(table_surf, (self.config["width"] // 2 - 450, self.config["height"] // 2 - 350))

        if self.cat_left_img: self.screen.blit(self.cat_left_img, self.cat_left_pos)
        if self.cat_right_img: self.screen.blit(self.cat_right_img, self.cat_right_pos)

        self.paw_left.draw(self.screen)
        self.paw_right.draw(self.screen)
        self.ball.draw(self.screen)

        score_text = self.font_score.render(f"{self.score_left}  :  {self.score_right}", True, (255, 255, 255))
        self.screen.blit(score_text, (self.config["width"] // 2 - score_text.get_width() // 2, 30))

        self.btn_pause_rect = pygame.Rect(self.config["width"] - 160, 20, 60, 60)
        pygame.draw.rect(self.screen, (255, 200, 50), self.btn_pause_rect, border_radius=15)
        pygame.draw.rect(self.screen, (80, 40, 0), (self.btn_pause_rect.x + 18, self.btn_pause_rect.y + 15, 8, 30),
                         border_radius=4)
        pygame.draw.rect(self.screen, (80, 40, 0), (self.btn_pause_rect.x + 34, self.btn_pause_rect.y + 15, 8, 30),
                         border_radius=4)

        self.btn_menu_rect = pygame.Rect(self.config["width"] - 80, 20, 60, 60)
        pygame.draw.rect(self.screen, (255, 105, 180), self.btn_menu_rect, border_radius=15)
        pygame.draw.polygon(self.screen, (255, 255, 255), [(self.btn_menu_rect.centerx, self.btn_menu_rect.y + 12),
                                                           (self.btn_menu_rect.x + 12, self.btn_menu_rect.y + 28),
                                                           (self.btn_menu_rect.right - 12, self.btn_menu_rect.y + 28)])
        pygame.draw.rect(self.screen, (255, 255, 255), (self.btn_menu_rect.x + 18, self.btn_menu_rect.y + 28, 24, 20),
                         border_radius=3)

    def draw_pause(self):
        """Отрисовывает экран паузы с затемнением фона и кнопками «Продолжить» и «В меню»"""
        overlay = pygame.Surface((self.config["width"], self.config["height"]))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        pause_text = self.font_large.render("ПАУЗА", True, (255, 255, 255))
        self.screen.blit(pause_text, (self.config["width"] // 2 - pause_text.get_width() // 2, 200))

        resume_text = self.font_mid.render("Продолжить", True, (0, 0, 0))
        menu_text = self.font_mid.render("В главное меню", True, (255, 255, 255))

        btn_resume = pygame.Rect(0, 0, resume_text.get_width() + 60, 60)
        btn_resume.center = (self.config["width"] // 2, 350)
        pygame.draw.rect(self.screen, (100, 200, 100), btn_resume, border_radius=30)
        self.screen.blit(resume_text, (btn_resume.centerx - resume_text.get_width() // 2,
                                       btn_resume.centery - resume_text.get_height() // 2))

        btn_menu = pygame.Rect(0, 0, menu_text.get_width() + 60, 60)
        btn_menu.center = (self.config["width"] // 2, 440)
        pygame.draw.rect(self.screen, (255, 105, 180), btn_menu, border_radius=30)
        self.screen.blit(menu_text, (btn_menu.centerx - menu_text.get_width() // 2,
                                     btn_menu.centery - menu_text.get_height() // 2))

        return btn_resume, btn_menu

    def save_result_json(self):
        """Сохраняет результаты текущей игровой сессии в файл results/results.json"""
        data = {
            "player": self.player_name,
            "date": str(datetime.datetime.now()),
            "difficulty": self.difficulty,
            "score_left": self.score_left,
            "score_right": self.score_right
        }
        
        if not os.path.exists('results'):
            os.makedirs('results')
            
        file_path = 'results/results.json'
        
        # Если файл уже существует, читаем старые данные
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    results = json.load(f)
                    if not isinstance(results, list): # если старый формат (словарь), оборачиваем в список
                        results = [results]
            except json.JSONDecodeError:
                results = []
        else:
            results = []

        # Добавляем новую запись
        results.append(data)

        # Записываем весь список обратно в файл
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

    def run(self):
        """
        Запускает и поддерживает основной цикл игры
        Обрабатывает события мыши, переключает экраны (меню, игра, пауза) 
        и вызывает соответствующие методы отрисовки
        """
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.save_result_json()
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
"""
Главный модуль запуска игры
Обрабатывает аргументы командной строки и запускает игровой цикл
"""
import argparse
from game.game_logic import CatPong

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Игра Милый Пинг-Понг")
    parser.add_argument('--player', type=str, default='Игрок', help='Имя игрока')
    parser.add_argument('--difficulty', type=str, default='normal', choices=['easy', 'normal', 'hard'], help='Сложность')
    
    args = parser.parse_args()

    # Создаем игру и передаем туда имя игрока и сложность (в класс игры)
    game = CatPong(player_name=args.player, difficulty=args.difficulty)
    game.run()
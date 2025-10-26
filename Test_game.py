import unittest
from unittest.mock import MagicMock
from game_logic import Game2048
from db import save_game, load_game, update_leaderboard, get_user_stats, delete_game, get_leaderboard
from bot import ( register, save_user_name, start_game, send_main_menu, show_leaderboard, help, handle_move, save_game)
from telegram import ForceReply

class TestGame2048(unittest.TestCase):

    def setUp(self):
        """Инициализация тестов"""
        self.game = Game2048()  # Создаем новую игру
        self.chat_id = 1
        self.user_id = 123
        self.name = "TestName"
        self.score = 2048
        self.max_tile = 1024
        self.mock_update = MagicMock()
        self.mock_context = MagicMock()

# Регистрация
    def test_register(self):
        """Тест регистрации пользователя."""
        self.mock_update.effective_user.id = 12345
        self.mock_update.message.reply_text = MagicMock()

        response = register(self.mock_update, self.mock_context)

        self.mock_update.message.reply_text.assert_called_with(
            "Пожалуйста, введите своё имя для таблицы лидеров:",
            reply_markup=ForceReply(selective=True),
        )
        self.assertEqual(response, range(1), "Регистрация должна возвращать состояние REGISTER_NAME.")
    #Создание игры
    def test_create_game(self):
        """Проверка создания игры"""
        self.assertEqual(len(self.game.board), 4)  # Должна быть 4x4 доска
        self.assertTrue(any(2 in row or 4 in row for row in self.game.board))  # Должны быть плитки 2 или 4
    #Сохраненная игра
    def test_save_and_load_game(self):
        """Проверка сохранения и загрузки состояния игры"""
        initial_board = self.game.board
        save_game(self.chat_id, initial_board)  # Сохраняем состояние игры

        loaded_board = load_game(self.chat_id)  # Загружаем состояние игры
        self.assertEqual(initial_board, loaded_board)  # Проверяем, что состояние совпадает


    #Управление игровым процессом
    def test_initial_board(self):
        """Тест начального состояния доски."""
        non_empty_tiles = sum(cell != 0 for row in self.game.board for cell in row)
        self.assertEqual(non_empty_tiles, 2, "Начальная доска должна содержать 2 непустых плитки.")

    def test_add_new_tile(self):
        """Тест добавления новой плитки."""
        self.game.add_new_tile()
        non_empty_tiles = sum(cell != 0 for row in self.game.board for cell in row)
        self.assertEqual(non_empty_tiles, 3, "После добавления новой плитки их должно быть 3.")

    def test_get_max_tile(self):
        # Проверим, что функция возвращает максимальную плитку на поле
        self.game.board = [
            [2, 4, 8, 16],
            [4, 8, 16, 32],
            [8, 16, 32, 64],
            [16, 32, 64, 128]
        ]
        self.assertEqual(self.game.get_max_tile(), 128, "Максимальная плитка должна быть 128.")

     #просмотр статистики
    def test_get_user_stats(self):
        """Тест получения статистики пользователя."""
        update_leaderboard(self.user_id, self.name, 1024, max_tile=128)
        stats = get_user_stats(self.user_id)
        self.assertIsNotNone(stats, "Статистика пользователя должна быть доступна.")
        self.assertEqual(stats["name"], self.name, "Имя пользователя в статистике должно совпадать.")
        self.assertEqual(stats["score"], 2048, "Счет пользователя должен совпадать с обновленным.")

     #просмотр таблицы лидеров
    def test_show_leaderboard(self):
        """Тест отображения таблицы лидеров."""
        show_leaderboard(self.mock_update, self.mock_context)
        self.mock_update.message.reply_text.assert_called()

    #обновление таблицы лидеров
    def test_update_leaderboard(self):
        """Проверка обновления таблицы лидеров"""
        update_leaderboard(self.user_id, self.name, self.score, self.max_tile)  # Обновляем таблицу лидеров

        stats = get_user_stats(self.user_id)  # Получаем статистику пользователя
        self.assertEqual(stats['name'], self.name)  # Проверяем имя
        self.assertEqual(stats['score'], self.score)  # Проверяем лучший счет
        self.assertEqual(stats['max_tile'], self.max_tile)  # Проверяем максимальную плитку

    #Запись лучшего результата игры
    def test_update_leaderboard(self):
        """Проверка обновления таблицы лидеров"""
        update_leaderboard(self.user_id, self.name, self.score, self.max_tile)  # Обновляем таблицу лидеров

        stats = get_user_stats(self.user_id)  # Получаем статистику пользователя
        self.assertEqual(stats['name'], self.name)  # Проверяем имя
        self.assertEqual(stats['score'], self.score)  # Проверяем лучший счет
        self.assertEqual(stats['max_tile'], self.max_tile)  # Проверяем максимальную плитку

    #Вывод главного меню
    def test_send_main_menu(self):
        """Тест отправки главного меню."""
        send_main_menu(self.mock_update)

        args, kwargs = self.mock_update.message.reply_text.call_args
        self.assertIn("Выберите действие:", args[0])
        self.assertTrue("reply_markup" in kwargs and kwargs["reply_markup"] is not None)


    def test_help_command(self):
        """Тест команды помощи."""
        help(self.mock_update, self.mock_context)

        self.mock_update.message.reply_text.assert_called()
        args, _ = self.mock_update.message.reply_text.call_args
        self.assertIn("Команды для игры", args[0], "Сообщение помощи должно содержать список команд.")

if __name__ == '__main__':
    unittest.main()



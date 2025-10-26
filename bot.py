# Токен бота "7905017923:AAFhfErzf91jlySBTNf1Oz8pHU-vaP_q3MY"
import logging
from telegram import Bot, Update, ReplyKeyboardMarkup, ForceReply, ParseMode
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler
from db import save_game, load_game, delete_game, update_leaderboard, get_leaderboard, get_user_stats
from game_logic import Game2048
from graphics import generate_image
from collections import defaultdict

# Токен вашего бота
TOKEN = "7905017923:AAFhfErzf91jlySBTNf1Oz8pHU-vaP_q3MY"
bot = Bot(TOKEN)

# Хранилища для игр, пользователей и достижений
games = {}
user_data = defaultdict(dict)
achievements = defaultdict(list)

# Константа для регистрации пользователя
REGISTER_NAME = range(1)

# Логирование
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Обработчик ошибок
def error_handler(update, context):
    logger.error(msg="Exception while handling an update:", exc_info=context.error)
    if update:
        update.message.reply_text(
            "Произошла ошибка! Мы уже работаем над её исправлением. Попробуйте ещё раз."
        )

# Регистрация пользователя
def register(update, context):
    user_id = update.effective_user.id
    if user_id in user_data:
        update.message.reply_text("Вы уже зарегистрированы!")
        send_main_menu(update)
        return ConversationHandler.END

    update.message.reply_text(
        "Пожалуйста, введите своё имя для таблицы лидеров:",
        reply_markup=ForceReply(selective=True),
    )
    return REGISTER_NAME

def save_user_name(update, context):
    user_id = update.effective_user.id
    name = update.message.text.strip()

    if len(name) < 3 or len(name) > 20:
        update.message.reply_text("Имя должно быть от 3 до 20 символов. Попробуйте снова.")
        return REGISTER_NAME

    if user_id in user_data:
        update.message.reply_text("Вы уже зарегистрированы!")
        send_main_menu(update)
        return ConversationHandler.END

    user_data[user_id] = name
    update_leaderboard(user_id, name, 0)

    update.message.reply_text(f"Спасибо, {name}! Вы успешно зарегистрированы.")
    send_main_menu(update)
    return ConversationHandler.END

def cancel_registration(update, context):
    update.message.reply_text("Регистрация отменена.")
    send_main_menu(update)
    return ConversationHandler.END

# Новогоднее приветствие
def send_welcome_message(update):
    welcome_text = (
        "✨ Добро пожаловать в новогоднюю игру 2048! ✨\n"
        "🎄 Почувствуйте дух праздника, объединяя плитки и достигая новых рекордов! 🎅\n"
        "❄️ Здесь вас ждут:\n"
        "- Весёлая игра с новогодним дизайном 🎁\n"
        "- Таблица лидеров для самых лучших игроков 🏆\n"
        "- Ваша персональная статистика 📊\n\n"
        "🎉 Удачи в игре! Начнём? Нажмите 🎅 Начать игру! 🎉"
    )
    update.message.reply_text(welcome_text, parse_mode=ParseMode.MARKDOWN)

# Основное меню
def send_main_menu(update):
    keyboard = [
        ["🎅 Начать игру", "🎄 Новая игра", "🏆 Таблица лидеров"],
        ["✍️ Регистрация", "📊 Статистика", "❓ Помощь"],
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    update.message.reply_text("Выберите действие:", reply_markup=reply_markup)

# Старт игры
def start_game(update, context):
    chat_id = update.effective_chat.id

    saved_board = load_game(chat_id)
    if saved_board:
        game = Game2048()
        game.board = saved_board
        games[chat_id] = game
        update.message.reply_text("Ваш прогресс восстановлен!")
    else:
        games[chat_id] = Game2048()
        update.message.reply_text("Игра началась!")

    send_board_image(update, context)

# Новая игра
def new_game(update, context):
    chat_id = update.effective_chat.id
    games[chat_id] = Game2048()
    delete_game(chat_id)
    update.message.reply_text("Новая игра началась!")
    send_board_image(update, context)

# Показ таблицы лидеров
def show_leaderboard(update, context):
    leaderboard = get_leaderboard()
    if leaderboard:
        leaderboard_text = "🏆 Таблица лидеров:\n"
        leaderboard_text += "\n".join(
            [f"{rank + 1}. {name}: {score}" for rank, (name, score) in enumerate(leaderboard)]
        )
    else:
        leaderboard_text = "Таблица лидеров пуста."
    update.message.reply_text(leaderboard_text)

# Просмотр статистики игрока
def show_stats(update, context):
    user_id = update.effective_user.id
    stats = get_user_stats(user_id)
    if stats:
        stats_text = f"📊 Статистика для {user_data[user_id]}:\n"
        stats_text += f"Сыграно игр: {stats['games_played']}\n"
        stats_text += f"Лучший результат: {stats['best_move']}\n"
    else:
        stats_text = "Ваша статистика пока пуста."
    update.message.reply_text(stats_text)

# Генерация и отправка изображения
def send_board_image(update, context):
    chat_id = update.effective_chat.id
    img = generate_image(games[chat_id].board)
    img_path = f"{chat_id}.png"
    img.save(img_path)
    context.bot.send_photo(chat_id, photo=open(img_path, "rb"))

    keyboard = [
        ["⬆️"],
        ["⬅️", "🎁 Меню", "➡️"],
        ["⬇️"],
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    update.message.reply_text("Выберите направление для хода:", reply_markup=reply_markup)

# Обработка ходов
def handle_move(update, context):
    chat_id = update.effective_chat.id

    if update.message.text == "🎁 Меню":
        if chat_id in games:
            del games[chat_id]
        send_main_menu(update)
        return

    if chat_id not in games:
        update.message.reply_text(
            "Начните игру командой '🎅 Начать игру' или вернитесь в меню: 🎁 Меню."
        )
        return

    direction_map = {"⬆️": "UP", "⬇️": "DOWN", "⬅️": "LEFT", "➡️": "RIGHT"}
    direction = direction_map.get(update.message.text)

    if direction:
        game = games[chat_id]
        old_board = [row[:] for row in game.board]
        game.move(direction)

        if game.board == old_board:
            update.message.reply_text("Невозможный ход! Попробуйте другое направление.")
        else:
            if game.is_game_over():
                user_id = update.effective_user.id
                name = user_data.get(user_id, "Неизвестный игрок")
                max_tile = max(max(row) for row in game.board)
                update_leaderboard(user_id, name, max_tile)
                update.message.reply_text(
                    f"Игра окончена! Ваш результат: {max_tile}. Попробуйте снова."
                )
                del games[chat_id]
                delete_game(chat_id)
                send_main_menu(update)
            else:
                save_game(chat_id, game.board)
                send_board_image(update, context)
    else:
        update.message.reply_text("Неправильная команда! Попробуйте снова.")

# Помощь
def help(update, context):
    help_text = (
        "**Команды для игры**:\n"
        "- *🎅 Начать игру*: Начать новую игру\n"
        "- *🎄 Новая игра*: Перезапустить текущую игру\n"
        "- *🏆 Таблица лидеров*: Показать топ игроков\n"
        "- *✍️ Регистрация*: Зарегистрироваться для участия в таблице лидеров\n"
        "- *📊 Статистика*: Просмотреть свою статистику\n"
        "- *⬆️, ⬇️, ⬅️, ➡️*: Перемещение плиток на поле\n"
        "- *🎁 Меню*: Вернуться в главное меню\n"
    )
    update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

# Обработчик команды /start
def start(update, context):
    send_welcome_message(update)
    send_main_menu(update)

# Основной запуск
def main():
    updater = Updater(TOKEN, use_context=True)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("help", help))
    dispatcher.add_handler(MessageHandler(Filters.text("🎅 Начать игру"), start_game))
    dispatcher.add_handler(MessageHandler(Filters.text("🎄 Новая игра"), new_game))
    dispatcher.add_handler(MessageHandler(Filters.text("🏆 Таблица лидеров"), show_leaderboard))
    dispatcher.add_handler(MessageHandler(Filters.text("📊 Статистика"), show_stats))
    dispatcher.add_handler(MessageHandler(Filters.text("❓ Помощь"), help))

    registration_handler = ConversationHandler(
        entry_points=[MessageHandler(Filters.text("✍️ Регистрация"), register)],
        states={REGISTER_NAME: [MessageHandler(Filters.text & ~Filters.command, save_user_name)]},
        fallbacks=[CommandHandler("cancel", cancel_registration)],
    )
    dispatcher.add_handler(registration_handler)
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_move))
    dispatcher.add_error_handler(error_handler)

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
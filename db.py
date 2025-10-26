import sqlite3
import json

# Соединение с базой данных
conn = sqlite3.connect("2048_game_stats.db", check_same_thread=False)
cursor = conn.cursor()

# Проверка и создание таблиц
try:
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS game_boards (
        chat_id INTEGER PRIMARY KEY,
        board TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leaderboard (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        score INTEGER DEFAULT 0,
        games_played INTEGER DEFAULT 0,
        best_move INTEGER DEFAULT 0,
        max_tile INTEGER DEFAULT 0
    )
    """)

    # Проверка наличия нужных столбцов в таблице leaderboard
    cursor.execute("PRAGMA table_info(leaderboard)")
    existing_columns = {row[1] for row in cursor.fetchall()}
    required_columns = {"games_played", "best_move", "max_tile"}
    missing_columns = required_columns - existing_columns

    for column in missing_columns:
        if column == "games_played":
            cursor.execute("ALTER TABLE leaderboard ADD COLUMN games_played INTEGER DEFAULT 0")
        elif column == "best_move":
            cursor.execute("ALTER TABLE leaderboard ADD COLUMN best_move INTEGER DEFAULT 0")
        elif column == "max_tile":
            cursor.execute("ALTER TABLE leaderboard ADD COLUMN max_tile INTEGER DEFAULT 0")

    conn.commit()
except sqlite3.Error as e:
    print(f"Ошибка при инициализации базы данных: {e}")

# Функция сохранения состояния игры
def save_game(chat_id, board):
    try:
        cursor.execute(
            "REPLACE INTO game_boards (chat_id, board) VALUES (?, ?)",
            (chat_id, json.dumps(board))
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка сохранения игры: {e}")

# Функция загрузки состояния игры
def load_game(chat_id):
    try:
        cursor.execute("SELECT board FROM game_boards WHERE chat_id = ?", (chat_id,))
        result = cursor.fetchone()
        return json.loads(result[0]) if result else None
    except sqlite3.Error as e:
        print(f"Ошибка загрузки игры: {e}")
        return None

# Функция удаления состояния игры
def delete_game(chat_id):
    try:
        cursor.execute("DELETE FROM game_boards WHERE chat_id = ?", (chat_id,))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка удаления игры: {e}")

# Функция обновления таблицы лидеров
def update_leaderboard(user_id, name, score, max_tile=0):
    try:
        cursor.execute(
            '''
            INSERT INTO leaderboard (user_id, name, score, games_played, best_move, max_tile)
            VALUES (?, ?, ?, 1, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                score = CASE WHEN excluded.score > leaderboard.score THEN excluded.score ELSE leaderboard.score END,
                games_played = leaderboard.games_played + 1,
                best_move = CASE WHEN excluded.best_move > leaderboard.best_move THEN excluded.best_move ELSE leaderboard.best_move END,
                max_tile = CASE WHEN excluded.max_tile > leaderboard.max_tile THEN excluded.max_tile ELSE leaderboard.max_tile END
            ''',
            (user_id, name, score, score, max_tile)
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка обновления таблицы лидеров: {e}")

# Функция получения таблицы лидеров
def get_leaderboard():
    try:
        cursor.execute("SELECT name, score FROM leaderboard ORDER BY score DESC LIMIT 10")
        return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Ошибка получения таблицы лидеров: {e}")
        return []

# Функция получения статистики пользователя
def get_user_stats(user_id):
    try:
        cursor.execute(
            "SELECT name, score, games_played, best_move, max_tile FROM leaderboard WHERE user_id = ?",
            (user_id,)
        )
        result = cursor.fetchone()
        return {
            "name": result[0],
            "score": result[1],
            "games_played": result[2],
            "best_move": result[3],
            "max_tile": result[4],
        } if result else None
    except sqlite3.Error as e:
        print(f"Ошибка получения статистики пользователя: {e}")
        return None

# Закрытие соединения при завершении программы
def close_connection():
    try:
        conn.close()
    except sqlite3.Error as e:
        print(f"Ошибка при закрытии соединения с базой данных: {e}")
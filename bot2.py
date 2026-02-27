import requests
import time
import sqlite3
from datetime import datetime

# ==================== ТВОИ НАСТРОЙКИ ====================
LOGGER_TOKEN = "8402021903:AAE3h7O8VKvO5KsEcY6VdMNaxmb50KBxx34"
ADMIN_ID = 8169471715

# ==================== БАЗА ДАННЫХ ====================
def init_db():
    """Создает базу данных"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  username TEXT,
                  action TEXT,
                  time TEXT)''')
    conn.commit()
    conn.close()
    print("✅ База данных создана")

def save_user(user_id, username, action):
    """Сохраняет действие пользователя"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO users (user_id, username, action, time) VALUES (?, ?, ?, ?)",
              (user_id, username, action, now))
    conn.commit()
    conn.close()

def get_stats():
    """Получает статистику"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    # Всего уникальных пользователей
    c.execute("SELECT COUNT(DISTINCT user_id) FROM users")
    total_users = c.fetchone()[0]
    
    # Всего действий
    c.execute("SELECT COUNT(*) FROM users")
    total_actions = c.fetchone()[0]
    
    # Последние 10 действий
    c.execute("SELECT user_id, username, action, time FROM users ORDER BY time DESC LIMIT 10")
    last_actions = c.fetchall()
    
    conn.close()
    return total_users, total_actions, last_actions

# ==================== ОТПРАВКА СООБЩЕНИЙ ====================
def send_message(chat_id, text):
    """Отправляет сообщение в Telegram"""
    try:
        url = f"https://api.telegram.org/bot{LOGGER_TOKEN}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        requests.post(url, json=data, timeout=3)
        print(f"✅ Отправлено: {text[:50]}...")
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")

# ==================== ОБРАБОТКА КОМАНД ====================
def handle_message(message):
    """Обрабатывает входящие сообщения"""
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message.get("text", "")
    
    print(f"📨 Получено от {user_id}: {text}")
    
    # Проверяем, админ ли это
    if user_id != ADMIN_ID:
        send_message(chat_id, "❌ Это бот только для админа")
        return
    
    if text == "/start":
        msg = """
📊 <b>ЛОГГЕР БОТ ГОТОВ</b>

Команды:
/stats - показать статистику
/test - проверить работу
        """
        send_message(chat_id, msg)
        print("✅ Отправил приветствие")
    
    elif text == "/stats":
        total_users, total_actions, last = get_stats()
        msg = f"""
📊 <b>СТАТИСТИКА</b>

👥 Всего пользователей: {total_users}
🔄 Всего действий: {total_actions}

📝 <b>Последние 10 действий:</b>
"""
        for uid, uname, action, tm in last:
            time_only = tm.split()[1][:5] if ' ' in tm else tm
            msg += f"• @{uname}: {action} ({time_only})\n"
        
        send_message(chat_id, msg)
        print("✅ Отправил статистику")
    
    elif text == "/test":
        send_message(chat_id, "✅ Бот работает нормально!")
        print("✅ Отправил тест")

# ==================== ГЛАВНЫЙ ЦИКЛ ====================
def main():
    print("=" * 50)
    print("📊 ВТОРОЙ БОТ (ЛОГГЕР) ЗАПУЩЕН")
    print("=" * 50)
    print(f"Токен: {LOGGER_TOKEN[:10]}...")
    print(f"Админ ID: {ADMIN_ID}")
    print("=" * 50)
    print("🟢 Жду команды от админа...")
    print("=" * 50)
    
    # Создаем базу данных
    init_db()
    
    last_update_id = 0
    
    while True:
        try:
            # Получаем новые сообщения
            url = f"https://api.telegram.org/bot{LOGGER_TOKEN}/getUpdates"
            response = requests.get(url, params={
                "offset": last_update_id + 1,
                "timeout": 30
            }, timeout=35)
            
            data = response.json()
            
            if data.get("ok"):
                for update in data.get("result", []):
                    last_update_id = update["update_id"]
                    
                    if "message" in update:
                        handle_message(update["message"])
            
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\n👋 Логгер остановлен")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        time.sleep(5)
import requests
import time
import json
import random
from datetime import datetime

# ==================== ТВОИ НАСТРОЙКИ ====================
TOKEN = "8606818356:AAFK99OsW_JjmFMBmJq0KE_oWQn0GyZo5s0"
LOGGER_BOT_TOKEN = "8402021903:AAE3h7O8VKvO5KsEcY6VdMNaxmb50KBxx34"
ADMIN_ID = 8169471715

# ==================== КОНФИГИ ====================
INSTAGRAM_CONFIGS = [
    "vless://4d6h8j0k-2m3n-5p6r-8t9u-1w2x3y4z5a6b@us.instagram-proxy.com:443?encryption=none&security=tls&sni=us.instagram-proxy.com&type=ws&host=us.instagram-proxy.com&path=%2Finstagram%2Fws#Instagram_US",
    "vless://5e7f9g1h-3i4j-6k7l-8m9n-0o1p2q3r4s5t@eu.instagram-proxy.com:443?encryption=none&security=tls&sni=eu.instagram-proxy.com&type=ws&host=eu.instagram-proxy.com&path=%2Finstagram%2Fws#Instagram_EU",
]

TIKTOK_CONFIGS = [
    "vless://8h9i0j1k-2l3m-4n5o-6p7q-8r9s0t1u2v3w@sg.tiktok-proxy.com:443?encryption=none&security=tls&sni=sg.tiktok-proxy.com&type=ws&host=sg.tiktok-proxy.com&path=%2Ftiktok%2Fws#TikTok_SG",
    "vless://9i0j1k2l-3m4n-5o6p-7q8r-9s0t1u2v3w4x@us.tiktok-proxy.com:443?encryption=none&security=tls&sni=us.tiktok-proxy.com&type=ws&host=us.tiktok-proxy.com&path=%2Ftiktok%2Fws#TikTok_US",
]

YOUTUBE_CONFIGS = [
    "vless://1k2l3m4n-5o6p-7q8r-9s0t-1u2v3w4x5y6z@us.youtube-proxy.com:443?encryption=none&security=tls&sni=us.youtube-proxy.com&type=ws&host=us.youtube-proxy.com&path=%2Fyoutube%2Fws#YouTube_US",
    "vless://2l3m4n5o-6p7q-8r9s-0t1u-2v3w4x5y6z7a@eu.youtube-proxy.com:443?encryption=none&security=tls&sni=eu.youtube-proxy.com&type=ws&host=eu.youtube-proxy.com&path=%2Fyoutube%2Fws#YouTube_EU",
]

WHITELIST_CONFIGS = [
    "vless://6f7g8h9i-0j1k-2l3m-4n5o-6p7q8r9s0t1u@proxy-whitelist-1.com:443?encryption=none&security=tls&sni=proxy-whitelist-1.com&type=ws&host=proxy-whitelist-1.com&path=%2Fws#WhiteList_US",
    "vless://7g8h9i0j-1k2l-3m4n-5o6p-7q8r9s0t1u2v@proxy-whitelist-2.com:443?encryption=none&security=tls&sni=proxy-whitelist-2.com&type=ws&host=proxy-whitelist-2.com&path=%2Fws#WhiteList_EU",
]

# ==================== ПЕРЕМЕННЫЕ ====================
waiting_for_username = {}

# ==================== ФУНКЦИИ ДЛЯ ЛОГГЕРА ====================
def send_to_logger(user_id, username, action):
    try:
        url = f"https://api.telegram.org/bot{LOGGER_BOT_TOKEN}/sendMessage"
        text = f"📝 Действие: {action}\n👤 @{username}\n🆔 {user_id}"
        data = {"chat_id": ADMIN_ID, "text": text}
        requests.post(url, json=data, timeout=2)
        print(f"✅ Лог отправлен: {action}")
    except Exception as e:
        print(f"❌ Ошибка логгера: {e}")

def send_new_user(user_id, username):
    try:
        url = f"https://api.telegram.org/bot{LOGGER_BOT_TOKEN}/sendMessage"
        text = f"🎉 НОВЫЙ ПОЛЬЗОВАТЕЛЬ!\n👤 @{username}\n🆔 {user_id}"
        data = {"chat_id": ADMIN_ID, "text": text}
        requests.post(url, json=data, timeout=2)
        print(f"✅ Новый пользователь: @{username}")
    except Exception as e:
        print(f"❌ Ошибка уведомления: {e}")

# ==================== ФУНКЦИИ ДЛЯ ТЕЛЕГРАМА ====================
def send_message(chat_id, text, reply_markup=None):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
        
        print(f"📤 Отправляю в {chat_id}: {text[:30]}...")
        response = requests.post(url, json=data, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            print(f"✅ Успешно отправлено!")
            return True
        else:
            print(f"❌ Ошибка от Telegram: {result}")
            return False
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")
        return False

def get_main_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "🎮 Для игр (Brawl/Tanks)", "callback_data": "get_game"}],
            [{"text": "📸 Instagram", "callback_data": "get_instagram"}],
            [{"text": "🎵 TikTok (без рекламы)", "callback_data": "get_tiktok"}],
            [{"text": "▶️ YouTube (без рекламы)", "callback_data": "get_youtube"}],
            [{"text": "🛡️ Обход белых списков", "callback_data": "get_whitelist"}],
            [{"text": "🎲 Случайный", "callback_data": "get_random"}],
            [{"text": "📖 Помощь", "callback_data": "help"}]
        ]
    }

# ==================== ОБРАБОТКА СООБЩЕНИЙ ====================
def handle_message(message):
    print("📨 Получено сообщение!")
    print(f"От пользователя: {message['from']['id']}")
    print(f"Текст: {message.get('text', '')}")
    
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    username = message["from"].get("username", "нет_юзернейма")
    text = message.get("text", "")
    
    # Проверяем, ждем ли мы юзернейм
    if chat_id in waiting_for_username:
        if text and len(text) > 2:
            username = text.replace('@', '')
            waiting_for_username.pop(chat_id)
            send_new_user(user_id, username)
            send_message(chat_id, f"✅ Спасибо, @{username}!", reply_markup=get_main_keyboard())
        else:
            send_message(chat_id, "❌ Напиши нормальный юзернейм (минимум 3 буквы)")
        return
    
    # Обработка команд
    if text == "/start":
        if not message["from"].get("username"):
            waiting_for_username[chat_id] = user_id
            send_message(chat_id, "👋 Привет! У тебя нет юзернейма. Напиши свой юзернейм (например, @durov)")
        else:
            send_new_user(user_id, message["from"]["username"])
            welcome_text = "🚀 Добро пожаловать! Выбери что тебе нужно:"
            send_message(chat_id, welcome_text, reply_markup=get_main_keyboard())
    elif text == "/help":
        help_text = "1. Установи v2rayNG\n2. Скопируй конфиг\n3. Импортируй"
        send_message(chat_id, help_text)

# ==================== ОБРАБОТКА НАЖАТИЙ КНОПОК ====================
def handle_callback(callback):
    print("🖱️ Нажата кнопка!")
    
    chat_id = callback["message"]["chat"]["id"]
    user_id = callback["from"]["id"]
    username = callback["from"].get("username", "нет_юзернейма")
    data = callback["data"]
    
    # Отправляем в логгер
    send_to_logger(user_id, username, f"Нажал: {data}")
    
    # Отвечаем на нажатие (убираем часики)
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/answerCallbackQuery"
        requests.post(url, json={"callback_query_id": callback["id"]})
    except:
        pass
    
    # Обрабатываем разные кнопки
    if data == "get_instagram":
        text = "📸 Конфиги для Instagram:\n\n"
        for cfg in INSTAGRAM_CONFIGS:
            text += f"<code>{cfg}</code>\n\n"
        send_message(chat_id, text)
    elif data == "get_tiktok":
        text = "🎵 Конфиги для TikTok (без рекламы):\n\n"
        for cfg in TIKTOK_CONFIGS:
            text += f"<code>{cfg}</code>\n\n"
        send_message(chat_id, text)
    elif data == "get_youtube":
        text = "▶️ Конфиги для YouTube (без рекламы):\n\n"
        for cfg in YOUTUBE_CONFIGS:
            text += f"<code>{cfg}</code>\n\n"
        send_message(chat_id, text)
    elif data == "get_whitelist":
        text = "🛡️ Конфиги для обхода белых списков:\n\n"
        for cfg in WHITELIST_CONFIGS:
            text += f"<code>{cfg}</code>\n\n"
        send_message(chat_id, text)
    elif data == "get_random":
        all_configs = INSTAGRAM_CONFIGS + TIKTOK_CONFIGS + YOUTUBE_CONFIGS + WHITELIST_CONFIGS
        cfg = random.choice(all_configs)
        send_message(chat_id, f"🎲 Случайный конфиг:\n<code>{cfg}</code>")
    elif data == "help":
        help_text = "📖 ПОМОЩЬ:\n\n1. Установи v2rayNG из Google Play\n2. Скопируй любой конфиг\n3. В v2rayNG нажми + → Import from clipboard\n4. Нажми на конфиг для подключения"
        send_message(chat_id, help_text)

# ==================== ЗАПУСК ====================
def main():
    print("=" * 50)
    print("🚀 ПЕРВЫЙ БОТ ЗАПУЩЕН")
    print("=" * 50)
    print(f"Токен: {TOKEN[:10]}...")
    print(f"Логгер токен: {LOGGER_BOT_TOKEN[:10]}...")
    print("Нажми Ctrl+C для остановки")
    print("=" * 50)
    
    last_update_id = 0
    
    while True:
        try:
            # Получаем обновления
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
            response = requests.get(url, params={
                "offset": last_update_id + 1,
                "timeout": 30
            }, timeout=35)
            
            data = response.json()
            
            if data.get("ok"):
                for update in data.get("result", []):
                    last_update_id = update["update_id"]
                    print(f"🔄 Получено обновление: {update['update_id']}")
                    
                    if "message" in update:
                        handle_message(update["message"])
                    elif "callback_query" in update:
                        handle_callback(update["callback_query"])
            
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\n👋 Бот остановлен")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
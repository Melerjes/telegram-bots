"""
БОТ №3 - Мониторинг и проверка конфигов
Проверяет работоспособность конфигов
"""

import requests
import time
import sqlite3
import socket
import json
import base64
import re
from datetime import datetime
import threading

# ==================== НАСТРОЙКИ ====================
LOGGER_TOKEN = "8402021903:AAE3h7O8VKvO5KsEcY6VdMNaxmb50KBxx34"
ADMIN_ID = 8169471715

# ==================== КОНФИГИ ДЛЯ ПРОВЕРКИ ====================
TEST_CONFIGS = [
    "vless://4d6h8j0k-2m3n-5p6r-8t9u-1w2x3y4z5a6b@us.instagram-proxy.com:443?encryption=none&security=tls&sni=us.instagram-proxy.com&type=ws&host=us.instagram-proxy.com&path=%2Finstagram%2Fws#Instagram_US",
    "vless://5e7f9g1h-3i4j-6k7l-8m9n-0o1p2q3r4s5t@eu.instagram-proxy.com:443?encryption=none&security=tls&sni=eu.instagram-proxy.com&type=ws&host=eu.instagram-proxy.com&path=%2Finstagram%2Fws#Instagram_EU",
    "vless://8h9i0j1k-2l3m-4n5o-6p7q-8r9s0t1u2v3w@sg.tiktok-proxy.com:443?encryption=none&security=tls&sni=sg.tiktok-proxy.com&type=ws&host=sg.tiktok-proxy.com&path=%2Ftiktok%2Fws#TikTok_SG",
    "vless://9i0j1k2l-3m4n-5o6p-7q8r-9s0t1u2v3w4x@us.tiktok-proxy.com:443?encryption=none&security=tls&sni=us.tiktok-proxy.com&type=ws&host=us.tiktok-proxy.com&path=%2Ftiktok%2Fws#TikTok_US",
]

# ==================== БАЗА ДАННЫХ ====================
def init_db():
    """Создаёт базу данных"""
    conn = sqlite3.connect('monitor.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS configs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  config TEXT UNIQUE,
                  last_check TEXT,
                  speed INTEGER,
                  working BOOLEAN)''')
    
    conn.commit()
    conn.close()
    print("✅ База данных создана")

# ==================== ПРОВЕРКА КОНФИГА ====================
def test_config(config):
    """Проверяет работает ли конфиг"""
    try:
        # Парсим хост и порт
        host = None
        port = None
        
        if config.startswith('vmess://'):
            try:
                b64 = config[8:] + '=' * (-len(config[8:]) % 4)
                data = json.loads(base64.b64decode(b64).decode())
                host = data.get('add')
                port = int(data.get('port', 443))
            except:
                return None
        else:
            match = re.search(r'@([^:]+):(\d+)', config)
            if match:
                host = match.group(1)
                port = int(match.group(2))
        
        if host and port:
            # Проверяем соединение
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            start = time.time()
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                speed = int((time.time() - start) * 1000)
                return speed
    except Exception as e:
        print(f"Ошибка проверки: {e}")
    
    return None

# ==================== СОХРАНЕНИЕ РЕЗУЛЬТАТА ====================
def save_result(config, speed):
    """Сохраняет результат проверки"""
    conn = sqlite3.connect('monitor.db')
    c = conn.cursor()
    
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    working = speed is not None
    
    c.execute('''INSERT OR REPLACE INTO configs 
                 (config, last_check, speed, working)
                 VALUES (?, ?, ?, ?)''',
              (config, now, speed, working))
    
    conn.commit()
    conn.close()
    
    return working

# ==================== ОТПРАВКА УВЕДОМЛЕНИЯ ====================
def send_notification(text):
    """Отправляет уведомление админу"""
    try:
        url = f"https://api.telegram.org/bot{LOGGER_TOKEN}/sendMessage"
        data = {"chat_id": ADMIN_ID, "text": text, "parse_mode": "HTML"}
        requests.post(url, json=data, timeout=5)
    except:
        pass

# ==================== ПРОВЕРКА ВСЕХ КОНФИГОВ ====================
def check_all():
    """Проверяет все конфиги"""
    print(f"\n🔄 Начинаю проверку... {datetime.now().strftime('%H:%M:%S')}")
    
    working_count = 0
    results = []
    
    for config in TEST_CONFIGS:
        speed = test_config(config)
        working = save_result(config, speed)
        
        if working:
            working_count += 1
            status = "✅"
        else:
            status = "❌"
        
        print(f"{status} {config[:50]}... ({speed if speed else 'таймаут'}ms)")
        results.append((config[:30], working, speed))
        time.sleep(1)
    
    # Отправляем отчёт
    report = f"📊 <b>ОТЧЁТ ПРОВЕРКИ</b>\n\n"
    report += f"🕐 {datetime.now().strftime('%H:%M:%S')}\n"
    report += f"✅ Рабочих: {working_count}/{len(TEST_CONFIGS)}\n\n"
    
    for cfg, work, sp in results:
        emoji = "✅" if work else "❌"
        report += f"{emoji} {cfg}... {sp if sp else 'таймаут'}ms\n"
    
    send_notification(report)
    print(f"✅ Проверка завершена. Рабочих: {working_count}/{len(TEST_CONFIGS)}")

# ==================== ОСНОВНОЙ ЦИКЛ ====================
def main():
    print("=" * 50)
    print("🤖 БОТ №3 - МОНИТОРИНГ КОНФИГОВ")
    print("=" * 50)
    
    init_db()
    
    # Сразу делаем первую проверку
    check_all()
    
    # Дальше проверяем каждый час
    while True:
        try:
            for i in range(60, 0, -1):
                print(f"\r⏳ До следующей проверки: {i} мин", end="")
                time.sleep(60)
            print()
            check_all()
        except KeyboardInterrupt:
            print("\n👋 Бот остановлен")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            time.sleep(300)

if __name__ == "__main__":
    main()
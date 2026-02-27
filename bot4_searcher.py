"""
БОТ №4 - Автоматический поиск новых конфигов
Ищет конфиги в интернете
"""

import requests
import time
import sqlite3
import re
from datetime import datetime

# ==================== НАСТРОЙКИ ====================
LOGGER_TOKEN = "8402021903:AAE3h7O8VKvO5KsEcY6VdMNaxmb50KBxx34"
ADMIN_ID = 8169471715

# Список источников для поиска конфигов
SOURCES = [
    "https://raw.githubusercontent.com/sakha1370/OpenRay/main/output/all_valid_proxies.txt",
    "https://raw.githubusercontent.com/sevcator/5ubscrpt10n/main/protocols/vl.txt",
    "https://raw.githubusercontent.com/yitong2333/proxy-minging/main/v2ray.txt",
    "https://raw.githubusercontent.com/Epodonios/v2ray-configs/main/Splitted-By-Protocol/trojan.txt",
]

# ==================== БАЗА ДАННЫХ ====================
def init_db():
    """Создаёт базу данных"""
    conn = sqlite3.connect('searcher.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS found_configs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  config TEXT UNIQUE,
                  source TEXT,
                  found_time TEXT)''')
    
    conn.commit()
    conn.close()
    print("✅ База данных создана")

# ==================== ИЗВЛЕЧЕНИЕ КОНФИГОВ ====================
def extract_configs(text):
    """Извлекает конфиги из текста"""
    if not text:
        return []
    
    configs = []
    patterns = ['vmess://', 'vless://', 'trojan://', 'ss://']
    
    for line in text.split('\n'):
        line = line.strip()
        if line and any(line.startswith(p) for p in patterns):
            if len(line) > 30 and len(line) < 500:
                configs.append(line)
    
    return configs

# ==================== ПРОВЕРКА ИСТОЧНИКА ====================
def check_source(url):
    """Проверяет источник на наличие новых конфигов"""
    try:
        print(f"  🔍 Проверяю: {url.split('/')[-1]}")
        
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, timeout=10, headers=headers)
        
        if response.status_code == 200:
            configs = extract_configs(response.text)
            
            # Сохраняем в базу
            conn = sqlite3.connect('searcher.db')
            c = conn.cursor()
            
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            new_count = 0
            
            for config in configs:
                try:
                    c.execute('''INSERT OR IGNORE INTO found_configs 
                                 (config, source, found_time)
                                 VALUES (?, ?, ?)''',
                              (config, url, now))
                    if c.rowcount > 0:
                        new_count += 1
                except:
                    pass
            
            conn.commit()
            conn.close()
            
            print(f"    Найдено: {len(configs)}, новых: {new_count}")
            return new_count, len(configs)
        else:
            print(f"    ❌ Ошибка загрузки")
            return 0, 0
            
    except Exception as e:
        print(f"    ❌ Ошибка: {e}")
        return 0, 0

# ==================== ПОИСКОВЫЙ ЦИКЛ ====================
def search_loop():
    """Бесконечный цикл поиска"""
    while True:
        print(f"\n🔄 ПОИСК НОВЫХ КОНФИГОВ [{datetime.now().strftime('%H:%M:%S')}]")
        print("=" * 50)
        
        total_new = 0
        total_found = 0
        
        for url in SOURCES:
            new, found = check_source(url)
            total_new += new
            total_found += found
            time.sleep(2)
        
        print("=" * 50)
        print(f"📊 ИТОГ: найдено {total_found}, новых {total_new}")
        
        # Отправляем отчёт если есть новые
        if total_new > 0:
            send_report(total_new, total_found)
        
        # Ждём 30 минут до следующего поиска
        print("⏳ Следующий поиск через 30 минут...")
        for i in range(30, 0, -1):
            print(f"\r   Осталось: {i} мин", end="")
            time.sleep(60)
        print()

def send_report(new, total):
    """Отправляет отчёт о новых конфигах"""
    try:
        url = f"https://api.telegram.org/bot{LOGGER_TOKEN}/sendMessage"
        text = f"""
🔍 <b>НАЙДЕНЫ НОВЫЕ КОНФИГИ!</b>

🕐 Время: {datetime.now().strftime('%H:%M:%S')}
📊 Всего найдено: {total}
✨ Новых: {new}

✅ Добавлены в базу
        """
        data = {"chat_id": ADMIN_ID, "text": text, "parse_mode": "HTML"}
        requests.post(url, json=data, timeout=5)
        print("✅ Отчёт отправлен")
    except:
        pass

# ==================== ЗАПУСК ====================
def main():
    print("=" * 50)
    print("🤖 БОТ №4 - ПОИСК КОНФИГОВ")
    print("=" * 50)
    
    init_db()
    print("✅ Бот запущен!")
    print("=" * 50)
    
    try:
        search_loop()
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен")

if __name__ == "__main__":
    main()
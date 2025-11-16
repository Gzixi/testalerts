import time
import requests
import telebot

# --- НАЛАШТУВАННЯ ТВОГО БОТА ---
TOKEN = "8350901873:AAGVcdq84zekc0toSO_kN9h9ssolVcyW748"
CHANNEL_ID = -1003340785042
# API_KEY (прибрано, оскільки використовуємо публічну кінцеву точку)

# ВАЖЛИВО! Використовуємо ID області для публічного API
# (ID Київської області — 10)
KYIV_REGION_ID = 10 

bot = telebot.TeleBot(TOKEN)
is_alert_now = False

def check_alert():
    # Публічна кінцева точка, яка не вимагає авторизації (токену)
    url = "https://api.alerts.in.ua/v1/alerts/active"
    
    # Робимо запит до публічного API без заголовка 'Authorization'
    try:
        r = requests.get(url).json()
    except requests.exceptions.RequestException as e:
        print(f"Помилка запиту до API: {e}")
        return False

    # Перевіряємо, чи є в списку активних тривог об'єкт з нашим ID (Київська обл.)
    # Публічна кінцева точка може не мати фільтрації за параметром ?region=...
    
    # Логіка: Шукаємо у відповіді регіон з ID, що відповідає Києву/Київській області.
    for alert in r:
        if alert.get('location_oblast_id') == KYIV_REGION_ID:
            return True # Тривога активна у Київській області

    return False # Тривог у Київській області немає

# --- ГОЛОВНИЙ ЦИКЛ ПЕРЕВІРКИ ---
while True:
    try:
        alert = check_alert()

        if alert and not is_alert_now:
            # Треба уточнити, що це може бути Київська область (не лише місто)
            bot.send_message(CHANNEL_ID, "🔴 **УВАГА!** Оголошено **Повітряну тривогу** у Києві та Київській області!", parse_mode='Markdown')
            is_alert_now = True

        if not alert and is_alert_now:
            bot.send_message(CHANNEL_ID, "🟢 **Відбій** повітряної тривоги у Києві та Київській області.", parse_mode='Markdown')
            is_alert_now = False

    except Exception as e:
        # Виводимо помилку, якщо Telegram-бот не відправив повідомлення
        print("Помилка під час виконання або відправки повідомлення:", e)

    # Затримка 20 секунд (не варто робити частіше, щоб не перевантажувати API)
    time.sleep(20)
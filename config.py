import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DATABASE_PATH = os.getenv("DATABASE_PATH", "masterbot.db")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")

TAJIKISTAN_CITIES = [
    {"ru": "Душанбе",    "en": "Dushanbe",    "tj": "Душанбе"},
    {"ru": "Худжанд",    "en": "Khujand",     "tj": "Хуҷанд"},
    {"ru": "Куляб",      "en": "Kulob",       "tj": "Кӯлоб"},
    {"ru": "Бохтар",     "en": "Bokhtar",     "tj": "Бохтар"},
    {"ru": "Хорог",      "en": "Khorog",      "tj": "Хоруғ"},
    {"ru": "Истаравшан", "en": "Istaravshan", "tj": "Истаравшан"},
    {"ru": "Исфара",     "en": "Isfara",      "tj": "Исфара"},
    {"ru": "Пенджикент", "en": "Panjakent",   "tj": "Панҷакент"},
    {"ru": "Турсунзода", "en": "Tursunzoda",  "tj": "Турсунзода"},
    {"ru": "Вахдат",     "en": "Vahdat",      "tj": "Ваҳдат"},
    {"ru": "Нурек",      "en": "Nurek",       "tj": "Нӯрак"},
    {"ru": "Гиссар",     "en": "Hisor",       "tj": "Ҳисор"},
    {"ru": "Яван",       "en": "Yovon",       "tj": "Ёвон"},
    {"ru": "Фархор",     "en": "Farkhor",     "tj": "Фархор"},
    {"ru": "Шаартуз",    "en": "Shaartuz",    "tj": "Шаартуз"},
    {"ru": "Канибадам",  "en": "Konibodom",   "tj": "Конибодом"},
    {"ru": "Бустон",     "en": "Buston",      "tj": "Бустон"},
    {"ru": "Левакант",   "en": "Levakant",    "tj": "Левакант"},
    {"ru": "Сарбанд",    "en": "Sarband",     "tj": "Сарбанд"},
    {"ru": "Рогун",      "en": "Roghun",      "tj": "Роғун"},
]

# Pricing note is now in strings.py ("pricing_note" key) — kept here as empty
# placeholder so existing imports don't break during transition.
GENERAL_PRICING_NOTE = ""  # use strings.t("pricing_note", lang) instead

# Structure: { key: { "label": str, "items": [(name, price), ...] } }
# "other" has no items — client types manually.
SERVICE_CATEGORIES = {
    "plumbing": {
        "label": "🚿 Сантехника",
        "items": [
            ("Замена смесителя",               "80–150 сом"),
            ("Установка унитаза",              "150–300 сом"),
            ("Устранение протечки",            "50–120 сом"),
            ("Прочистка канализации",          "80–200 сом"),
            ("Подключение стиральной машины",  "100–180 сом"),
            ("Установка бойлера",              "200–400 сом"),
        ],
    },
    "electrical": {
        "label": "💡 Электрика",
        "items": [
            ("Замена розетки / выключателя",  "30–60 сом"),
            ("Установка люстры",              "80–150 сом"),
            ("Прокладка проводки (точка)",    "40–100 сом"),
            ("Установка автомата",            "80–150 сом"),
        ],
    },
    "furniture": {
        "label": "🪚 Мебель",
        "items": [
            ("Сборка шкафа",   "150–400 сом"),
            ("Сборка кровати",  "80–200 сом"),
            ("Сборка кухни",   "300–800 сом"),
            ("Ремонт мебели",   "50–150 сом"),
        ],
    },
    "finishing": {
        "label": "🧱 Отделочные работы",
        "items": [
            ("Шпаклёвка (м²)",       "15–30 сом"),
            ("Покраска (м²)",        "10–25 сом"),
            ("Поклейка обоев (м²)",  "15–35 сом"),
            ("Укладка плитки (м²)",  "80–150 сом"),
            ("Ламинат (м²)",         "40–80 сом"),
        ],
    },
    "mounting": {
        "label": "🪜 Монтаж и крепёж",
        "items": [
            ("Установка полки",    "30–80 сом"),
            ("Крепление ТВ",      "100–200 сом"),
            ("Установка карниза",  "50–120 сом"),
            ("Навес зеркала",      "30–70 сом"),
        ],
    },
    "appliances": {
        "label": "📺 Техника",
        "items": [
            ("Установка ТВ",        "100–200 сом"),
            ("Подключение техники",  "50–120 сом"),
            ("Настройка интернета",  "50–100 сом"),
        ],
    },
    "moving": {
        "label": "🚚 Переезды",
        "items": [
            ("Разборка мебели",    "100–300 сом"),
            ("Погрузка/разгрузка",  "50–150 сом"),
            ("Вынос мусора",        "50–120 сом"),
        ],
    },
    "heating": {
        "label": "🌡️ Отопление",
        "items": [
            ("Установка радиатора",  "150–300 сом"),
            ("Замена батареи",       "150–350 сом"),
            ("Утепление окон",        "30–80 сом"),
        ],
    },
    "gas": {
        "label": "🔥 Газ",
        "items": [
            ("Подключение газовой плиты", "80–150 сом"),
        ],
    },
    "outdoor": {
        "label": "🌳 Двор / частный дом",
        "items": [
            ("Ремонт забора",           "от 200 сом"),
            ("Укладка брусчатки (м²)",  "80–150 сом"),
        ],
    },
    "other": {
        "label": "📋 Другое",
        "items": [],
    },
}

URGENCY_LEVELS = {
    "asap": "🔴 Срочно",
    "today": "🟠 Сегодня",
    "this_week": "🟡 На этой неделе",
    "flexible": "🟢 Не срочно",
}

# MESSAGES removed — all strings are now in strings.py via strings.t(key, lang).
MESSAGES: dict = {}  # kept as empty dict so old references fail loudly

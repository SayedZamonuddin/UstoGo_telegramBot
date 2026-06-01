"""
All user-facing strings for UstoGo in three languages: ru, en, tj (Tajik Cyrillic).
Admin-facing strings always use "ru" — pass lang="ru" when calling notify_admin helpers.
"""

# ── Sub-service item names per language ───────────────────────────────────────
# Prices live in config.py (SERVICE_CATEGORIES[key]["items"]).
# This dict provides translated names indexed by [lang][category_key][item_index].
SUBSERVICE_NAMES: dict[str, dict[str, list[str]]] = {
    "ru": {
        "plumbing":   ["Замена смесителя", "Установка унитаза", "Устранение протечки",
                       "Прочистка канализации", "Подключение стиральной машины", "Установка бойлера"],
        "electrical": ["Замена розетки / выключателя", "Установка люстры",
                       "Прокладка проводки (точка)", "Установка автомата"],
        "furniture":  ["Сборка шкафа", "Сборка кровати", "Сборка кухни", "Ремонт мебели"],
        "finishing":  ["Шпаклёвка (м²)", "Покраска (м²)", "Поклейка обоев (м²)",
                       "Укладка плитки (м²)", "Ламинат (м²)"],
        "mounting":   ["Установка полки", "Крепление ТВ", "Установка карниза", "Навес зеркала"],
        "appliances": ["Установка ТВ", "Подключение техники", "Настройка интернета"],
        "moving":     ["Разборка мебели", "Погрузка/разгрузка", "Вынос мусора"],
        "heating":    ["Установка радиатора", "Замена батареи", "Утепление окон"],
        "gas":        ["Подключение газовой плиты"],
        "outdoor":    ["Ремонт забора", "Укладка брусчатки (м²)"],
    },
    "en": {
        "plumbing":   ["Faucet replacement", "Toilet installation", "Leak repair",
                       "Drain cleaning", "Washing machine connection", "Water heater installation"],
        "electrical": ["Socket / switch replacement", "Chandelier installation",
                       "Wiring per point", "Circuit breaker installation"],
        "furniture":  ["Wardrobe assembly", "Bed assembly", "Kitchen assembly", "Furniture repair"],
        "finishing":  ["Plastering (m²)", "Painting (m²)", "Wallpapering (m²)",
                       "Tile laying (m²)", "Laminate (m²)"],
        "mounting":   ["Shelf installation", "TV mounting", "Curtain rod installation", "Mirror hanging"],
        "appliances": ["TV setup", "Appliance connection", "Internet setup"],
        "moving":     ["Furniture disassembly", "Loading / unloading", "Junk removal"],
        "heating":    ["Radiator installation", "Radiator replacement", "Window insulation"],
        "gas":        ["Gas stove connection"],
        "outdoor":    ["Fence repair", "Paving (m²)"],
    },
    "tj": {
        "plumbing":   ["Иваз кардани кран", "Насб кардани ҳоҷатхона", "Бартараф кардани нашт",
                       "Тоза кардани лула", "Пайваст кардани мошини ҷомашӯӣ", "Насб кардани бойлер"],
        "electrical": ["Иваз кардани розетка/калид", "Насб кардани чароғ",
                       "Кашидани сим (нуқта)", "Насб кардани автомат"],
        "furniture":  ["Ҷамъ кардани шкаф", "Ҷамъ кардани кат", "Ҷамъ кардани ошхона", "Таъмири мебел"],
        "finishing":  ["Гаҷкорӣ (м²)", "Рангкунӣ (м²)", "Часпонидани коғаз (м²)",
                       "Гузоштани кошӣ (м²)", "Ламинат (м²)"],
        "mounting":   ["Насб кардани рафча", "Насб кардани телевизор", "Насб кардани карниз", "Овехтани оина"],
        "appliances": ["Насб кардани телевизор", "Пайваст кардани техника", "Танзими интернет"],
        "moving":     ["Ҷудо кардани мебел", "Бор кардан/фаровардан", "Бурдани партов"],
        "heating":    ["Насб кардани радиатор", "Иваз кардани батарея", "Гармидиҳии тирезаҳо"],
        "gas":        ["Пайваст кардани плитаи газӣ"],
        "outdoor":    ["Таъмири девор", "Гузоштани санг (м²)"],
    },
}


def sub_name(cat_key: str, idx: int, lang: str) -> str:
    """Return the translated name for a sub-service item."""
    names = SUBSERVICE_NAMES.get(lang, SUBSERVICE_NAMES["ru"]).get(cat_key)
    if names and idx < len(names):
        return names[idx]
    fallback = SUBSERVICE_NAMES["ru"].get(cat_key, [])
    return fallback[idx] if idx < len(fallback) else cat_key


def plural_jobs(count: int, lang: str) -> str:
    """Return the correct plural form of 'request/job' for the given count and language."""
    if lang == "ru":
        if count % 10 == 1 and count % 100 != 11:
            return "заявка"
        elif 2 <= count % 10 <= 4 and not (12 <= count % 100 <= 14):
            return "заявки"
        return "заявок"
    if lang == "tj":
        return "дархост"
    return "request" if count == 1 else "requests"


# ── String tables ─────────────────────────────────────────────────────────────

_RU: dict[str, str | list] = {
    # Language picker (same in all langs — shown before language is known)
    "choose_language": "🌐 Выберите язык / Choose language / Забонро интихоб кунед:",

    # Role picker / welcome
    "welcome": (
        "👋 <b>Добро пожаловать в UstoGo!</b>\n\n"
        "Мы связываем вас с <b>проверенными местными мастерами</b> — "
        "электриками, сантехниками и другими специалистами.\n\n"
        "🔹 <b>Клиенты</b> — оставьте заявку, и квалифицированный мастер свяжется с вами.\n"
        "🔹 <b>Мастера</b> — зарегистрируйтесь и получайте заказы.\n\n"
        "Без посредников. Начнём!"
    ),
    "welcome_back_customer": "👋 С возвращением, <b>{name}</b>!",
    "welcome_back_master":   "👋 С возвращением, <b>{name}</b>!",
    "btn_i_need_master": "🔍 Мне нужен мастер",
    "btn_i_am_master":   "🛠️ Я мастер",

    # Persistent reply keyboard
    "btn_find_master":   "🔍 Найти мастера",
    "btn_my_requests":   "📋 Мои заявки",
    "btn_my_jobs":       "💼 Мои заказы",
    "btn_toggle_status": "🔄 Изменить статус",
    "btn_profile":       "👤 Профиль",
    "btn_help":          "❓ Помощь",

    # Inline keyboard generic
    "btn_confirm":       "✅ Подтвердить",
    "btn_cancel_action": "❌ Отменить",
    "btn_back":          "⬅️ Назад",
    "btn_done":          "✔️ Готово",
    "btn_other_service": "📋 Другое",
    "btn_accept":        "✅ Принять",
    "btn_accept_job":    "✅ Принять заказ",
    "btn_approve_master":"✅ Подтвердить мастера",
    "btn_reject_master": "❌ Отклонить",
    "btn_mark_complete": "✅ Отметить выполненным",
    "btn_leave_review":  "⭐ Оставить отзыв",
    "btn_write_to":      "💬 Написать {name}",
    "btn_write_to_client":"💬 Написать клиенту",
    "btn_write_to_master":"💬 Написать мастеру",

    # Urgency levels
    "urgency_asap":      "🔴 Срочно",
    "urgency_today":     "🟠 Сегодня",
    "urgency_this_week": "🟡 На этой неделе",
    "urgency_flexible":  "🟢 Не срочно",

    # Service category labels
    "svc_plumbing":   "🚿 Сантехника",
    "svc_electrical": "💡 Электрика",
    "svc_furniture":  "🪚 Мебель",
    "svc_finishing":  "🧱 Отделочные работы",
    "svc_mounting":   "🪜 Монтаж и крепёж",
    "svc_appliances": "📺 Техника",
    "svc_moving":     "🚚 Переезды",
    "svc_heating":    "🌡️ Отопление",
    "svc_gas":        "🔥 Газ",
    "svc_outdoor":    "🌳 Двор / частный дом",
    "svc_other":      "📋 Другое",

    # Pricing note
    "pricing_note": (
        "📌 <b>Стандартные тарифы:</b>  "
        "Выезд — 20–50 сом  •  Мин. заказ — 80–120 сом  •  Консультация — бесплатно/20 сом"
    ),

    # ── Customer flow ──────────────────────────────────────────────────────────
    "ask_service": (
        "Давайте найдём вам нужного специалиста! 🔎\n\n"
        "<b>Какая услуга вам нужна?</b>"
    ),
    "ask_service_other":    "Напишите, какая услуга вам нужна:",
    "service_other_recorded": (
        "Записал — <b>{detail}</b>.\n\n"
        "📍 <b>Выберите ваш город</b> или введите адрес вручную:"
    ),
    "ask_subservice":  "{label}\n{pricing}\n\n<b>Выберите вид работ:</b>",
    "city_and_urgency":"📍 Город: <b>{city}</b>\n\n⏰ <b>Насколько это срочно?</b>",
    "ask_urgency":     "⏰ <b>Насколько это срочно?</b>",
    "ask_name":        "👤 <b>Как вас зовут?</b>",
    "ask_phone":       "📱 <b>Укажите ваш контактный номер телефона:</b>",
    "request_summary": (
        "📋 <b>Ваша заявка</b>\n"
        "─────────────────────\n"
        "🏷️ Услуга: <b>{service}</b>\n"
        "📍 Адрес: <b>{location}</b>\n"
        "⏰ Срочность: {urgency}\n"
        "👤 Имя: {name}\n"
        "📱 Телефон: {phone}\n"
        "─────────────────────\n\n"
        "Всё верно?"
    ),
    "request_cancelled": "❌ Заявка отменена. Используйте /start чтобы начать заново.",
    "request_submitted": (
        "✅ <b>Заявка отправлена!</b>\n\n"
        "Мы уже уведомляем мастеров в вашем районе. "
        "Квалифицированный специалист свяжется с вами.\n\n"
        "📱 Держите телефон под рукой!\n\n"
        "Спасибо, что выбрали UstoGo! 🙏"
    ),
    "available_masters_header": "👷 Доступные мастера по запросу «{service}»:\n",
    "master_card":    "👤 {name}\n💰 {rate:,.0f} сомони  ·  {rating}\n📱 {phone}",
    "rating_new":     "Новый",
    "no_masters_found": (
        "📭 Сейчас нет доступных мастеров по запросу «{service}» "
        "по адресу {location}, но ваша заявка сохранена. "
        "Мы уведомим вас, как только кто-то станет доступен!"
    ),
    "use_buttons_below": "Используйте кнопки ниже для быстрого доступа:",

    # ── Master flow ────────────────────────────────────────────────────────────
    "ask_master_name": (
        "Отлично — давайте зарегистрируем вас! 💼\n\n"
        "<b>Как вас зовут? (ФИО)</b>"
    ),
    "master_greeting": (
        "Приятно познакомиться, <b>{name}</b>! 🤝\n\n"
        "📍 <b>В каком городе вы работаете?</b>\n"
        "<i>Выберите город или введите вручную:</i>"
    ),
    "city_and_ask_phone": "📍 Город: <b>{city}</b>\n\n📱 <b>Ваш контактный номер телефона:</b>",
    "ask_master_phone":   "📱 <b>Ваш контактный номер телефона:</b>",
    "ask_master_service": "🛠️ <b>Выберите вашу специализацию:</b>\n\n{pricing}",
    "market_rates":       "<b>Рыночные тарифы по данной категории:</b>\n{lines}",
    "ask_master_rate":    "💰 <b>Укажите вашу среднюю цену за выезд (сомони):</b>",
    "invalid_rate":       "⚠️ Введите корректное число (например 50):",
    "ask_master_experience": "📅 <b>Сколько лет у вас опыта работы?</b>",
    "invalid_experience":    "⚠️ Введите корректное число (например 5):",
    "ask_master_description":"✍️ <b>Напишите краткое описание вашего опыта:</b>",
    "master_profile_summary": (
        "📋 <b>Ваш профиль</b>\n"
        "─────────────────────\n"
        "👤 Имя: <b>{name}</b>\n"
        "📍 Город: <b>{location}</b>\n"
        "📱 Телефон: {phone}\n"
        "🛠️ Услуга: {service}\n"
        "💰 Цена: {rate:,.0f} сомони\n"
        "📅 Опыт: {experience} лет\n"
        "✍️ О себе: {description}\n"
        "─────────────────────\n\n"
        "Всё верно?"
    ),
    "registration_cancelled": "❌ Регистрация отменена. Используйте /start чтобы начать заново.",
    "master_registered": (
        "🎉 <b>Регистрация завершена!</b>\n\n"
        "Добро пожаловать, {name}! Теперь вы видны клиентам в городе <b>{location}</b>.\n\n"
        "📌 Вы будете получать уведомления о новых заказах.\n\n"
        "Используйте /myjobs для просмотра заказов.\n\nУдачи! 💪"
    ),

    # ── Notifications ──────────────────────────────────────────────────────────
    "notify_master_new_request": (
        "🔔 Новая заявка!\n\n"
        "🏷️ Услуга: {service}\n"
        "📍 Адрес: {location}\n"
        "⏰ Срочность: {urgency}\n"
        "📝 Описание: {description}\n"
        "👤 Клиент: {customer_name}\n\n"
        "Заинтересованы? Нажмите кнопку ниже."
    ),
    "notify_client_new_master": (
        "🔔 <b>Появился новый мастер!</b>\n\n"
        "По вашей заявке <b>#{req_id}</b> ({service}) "
        "зарегистрировался новый специалист в городе <b>{location}</b>.\n\n"
        "Ожидайте — мастер может откликнуться на вашу заявку."
    ),
    "notify_master_waiting_jobs": (
        "📋 В вашем городе <b>{count} {noun}</b> "
        "по специальности «{service}»!\n"
        "Используйте /myjobs чтобы просмотреть и принять их."
    ),

    # ── accept_job ─────────────────────────────────────────────────────────────
    "accept_toast": "✅ Заказ принят!",
    "master_accepted_message": (
        "✅ Вы приняли заказ!\n\n"
        "👤 Клиент: {customer_name}\n\n"
        "Клиент получит уведомление и сможет подтвердить или отклонить вас.\n"
        "Номер телефона клиента будет доступен после подтверждения."
    ),
    "notify_client_master_responded": (
        "🎉 Мастер откликнулся на вашу заявку!\n\n"
        "👤 {master_name}\n"
        "🛠️ {service}\n"
        "⭐ Рейтинг: {rating}/5 ({rating_count} отзывов)\n"
        "💰 Ставка: {rate:,.0f} сомони\n"
        "📱 Телефон: {phone}\n\n"
        "Напишите мастеру, уточните детали, затем подтвердите или отклоните его."
    ),

    # ── approve / reject ───────────────────────────────────────────────────────
    "client_approved_master": (
        "✅ <b>Отлично!</b> Вы подтвердили мастера.\n\n"
        "👷 <b>{master_name}</b>\n"
        "📱 {phone}\n\n"
        "Мастер свяжется с вами для уточнения деталей.\n"
        "После выполнения работы используйте /myrequests чтобы "
        "отметить заказ выполненным и оставить отзыв."
    ),
    "master_data_not_found": "⚠️ Не удалось найти данные мастера.",
    "notify_master_approved": (
        "👍 Клиент подтвердил вашу кандидатуру!\n\n"
        "👤 Клиент: {customer_name}\n"
        "📋 Заявка #{req_id}\n"
        "📱 Телефон: {phone}\n\n"
        "Свяжитесь с клиентом и договоритесь о деталях."
    ),
    "client_rejected_master": (
        "🔄 <b>Мастер отклонён.</b>\n\n"
        "Ваша заявка снова открыта — мы ищем другого специалиста. "
        "Вы получите уведомление, когда кто-то откликнется."
    ),
    "notify_master_rejected": (
        "😔 К сожалению, клиент отклонил вашу кандидатуру "
        "по заявке #{req_id}.\n\n"
        "Не расстраивайтесь — новые заказы появятся скоро!"
    ),
    "request_not_relevant": "⚠️ Эта заявка уже не актуальна.",

    # ── My jobs (master) ───────────────────────────────────────────────────────
    "not_a_master": (
        "❌ Команда /myjobs доступна только для мастеров.\n\n"
        "Вы зарегистрированы как клиент. "
        "Для просмотра ваших заявок используйте /myrequests."
    ),
    "not_registered":  "Вы не зарегистрированы. Используйте /start для регистрации.",
    "no_open_jobs":    "📭 Сейчас нет открытых заказов в вашем районе. Загляните позже!",
    "job_card": (
        "🔔 <b>Заявка #{req_id}</b>\n"
        "🏷️ {service}\n"
        "📍 {location}\n"
        "⏰ {urgency}\n"
        "📝 {description}\n"
    ),

    # ── My requests (customer) ─────────────────────────────────────────────────
    "no_requests":      "У вас пока нет заявок. Используйте /start чтобы создать.",
    "status_open":      "🟡 Открыта",
    "status_accepted":  "🟢 Принята",
    "status_completed": "✅ Выполнена",
    "request_card": (
        "📋 <b>Заявка #{req_id}</b>\n"
        "🏷️ {service} · {status}\n"
        "📍 {location}\n"
        "📝 {description}\n"
    ),
    "request_card_master": "\n👷 Мастер: {master_link} (⭐ {rating}/5)\n📱 {phone}\n",

    # ── Complete job ───────────────────────────────────────────────────────────
    "job_completed": (
        "✅ <b>Заказ отмечен как выполненный!</b>\n\n"
        "Хотите оставить отзыв о мастере?\n"
        "Используйте /myrequests чтобы увидеть ваши заявки и оставить отзыв."
    ),
    "job_complete_error": "⚠️ Не удалось обновить заявку.",

    # ── Review ─────────────────────────────────────────────────────────────────
    "ask_rating":   "⭐ <b>Оцените мастера (1-5 звёзд):</b>",
    "rating_given": "Вы поставили <b>{stars}</b>.\n\n💬 <b>Оставьте комментарий (или напишите «пропустить»):</b>",
    "skip_words":   ["пропустить", "skip", "гузаред"],
    "review_saved": "🙏 <b>Спасибо за ваш отзыв!</b> Это помогает другим клиентам и мотивирует мастеров.",
    "review_error": "⚠️ Не удалось сохранить отзыв.",

    # ── Availability ───────────────────────────────────────────────────────────
    "not_a_master_avail": (
        "❌ Команда /availability доступна только для мастеров.\n\n"
        "Вы зарегистрированы как клиент. Для поиска мастера используйте /start."
    ),
    "not_registered_avail": "Вы не зарегистрированы как мастер. Используйте /start для регистрации.",
    "status_available":   "🟢 Доступен",
    "status_unavailable": "🔴 Недоступен",
    "availability_updated": "Ваш статус обновлён: <b>{status}</b>",

    # ── Profile ────────────────────────────────────────────────────────────────
    "master_profile": (
        "👷 <b>Ваш профиль мастера</b>\n"
        "─────────────────────\n"
        "👤 {name}\n"
        "📍 {location}\n"
        "📱 {phone}\n"
        "🛠️ {services}\n"
        "💰 {rate:,.0f} сомони/выезд\n"
        "📅 Опыт: {experience} лет\n"
        "⭐ {rating}/5 ({rating_count} отзывов)\n"
        "Статус: {status}\n"
        "─────────────────────\n"
        "\nИспользуйте /availability для изменения статуса."
    ),
    "client_profile": (
        "👤 <b>Ваш профиль клиента</b>\n"
        "─────────────────────\n"
        "👤 {name}\n"
        "📍 {location}\n"
        "📱 {phone}\n"
        "─────────────────────\n"
        "\nИспользуйте /myrequests для просмотра ваших заявок."
    ),
    "not_registered_profile": "Вы ещё не зарегистрированы. Используйте /start чтобы начать!",

    # ── Help ───────────────────────────────────────────────────────────────────
    "help_text": (
        "📖 <b>Команды UstoGo</b>\n\n"
        "/start — Начать заново / создать заявку\n"
        "/profile — Посмотреть ваш профиль\n"
        "/myrequests — Ваши заявки (для клиентов)\n"
        "/myjobs — Открытые заказы (для мастеров)\n"
        "/availability — Изменить статус (для мастеров)\n"
        "/help — Показать это сообщение\n"
    ),

    # ── Cancel ─────────────────────────────────────────────────────────────────
    "operation_cancelled": "Операция отменена. Используйте /start чтобы начать заново.",

    # ── Hardcoded strings moved from bot.py (§9.7) ───────────────────────────
    "ask_city": "Выберите ваш город или введите адрес вручную:",
    "err_not_master_accept": "Вы не зарегистрированы как мастер.",
    "err_already_taken": "Этот заказ уже принят.",
    "err_accept_failed": "Не удалось принять заказ.",

    # ── Input validation (§1.5) ───────────────────────────────────────────────
    "invalid_phone": (
        "⚠️ Неверный формат номера. Введите номер в формате:\n"
        "+992XXXXXXXXX или 9XXXXXXXX (9 цифр)"
    ),
    "invalid_name": (
        "⚠️ Пожалуйста, введите корректное имя (2–100 символов, без цифр)."
    ),

    # ── Cancel request (§1.3) ─────────────────────────────────────────────────
    "btn_cancel_request": "❌ Отменить заявку",
    "request_cancelled_by_user": "✅ Заявка #{req_id} отменена.",
    "request_cancel_error": "⚠️ Не удалось отменить заявку (она уже принята или отменена).",
    "status_cancelled": "❌ Отменена",

    # ── Conversation fallback (§1.4) ──────────────────────────────────────────
    "conversation_fallback": (
        "🤔 Не понял. Пожалуйста, используйте кнопки выше или введите "
        "ожидаемое значение. Введите /cancel чтобы отменить текущую операцию."
    ),
    "conversation_timeout": (
        "⏰ Сессия истекла по таймауту. Используйте /start чтобы начать заново."
    ),

    # ── Multi-service for masters (§1.2) ──────────────────────────────────────
    "ask_master_services_multi": (
        "🛠️ <b>Выберите все ваши специализации</b> (можно несколько).\n"
        "Нажмите ✔️ Готово, когда закончите.\n\n{pricing}"
    ),
    "master_no_services_selected": "⚠️ Выберите хотя бы одну специализацию.",
    "master_profile_summary_multi": (
        "📋 <b>Ваш профиль</b>\n"
        "─────────────────────\n"
        "👤 Имя: <b>{name}</b>\n"
        "📍 Город: <b>{location}</b>\n"
        "📱 Телефон: {phone}\n"
        "🛠️ Услуги: {services}\n"
        "💰 Цена: {rate:,.0f} сомони\n"
        "📅 Опыт: {experience} лет\n"
        "✍️ О себе: {description}\n"
        "─────────────────────\n\n"
        "Всё верно?"
    ),

    # ── Admin (always ru, kept here for consistency) ───────────────────────────
    "admin_new_request": (
        "📥 <b>Новая заявка от клиента</b>\n\n"
        "👤 {name}\n📱 {phone}\n🏷️ {service}\n"
        "📍 {location}\n📝 {description}\n"
        "⏰ {urgency}\n🔔 Мастеров уведомлено: {notified}"
    ),
    "admin_master_accepted": (
        "✅ <b>Мастер принял заказ</b>\n\n"
        "👷 Мастер: {master_name} ({master_phone})\n"
        "👤 Клиент: {customer_name} — тел. {customer_phone}\n"
        "🏷️ {service}\n📍 {location}"
    ),
    "admin_client_rejected": (
        "❌ <b>Клиент отклонил мастера</b>\n\n"
        "📋 Заявка #{req_id}\n"
        "👷 Мастер: {master_name}\n"
        "Заявка снова открыта."
    ),
    "admin_new_master": (
        "🛠️ <b>Новый мастер зарегистрирован</b>\n\n"
        "👤 {name}\n📍 {location}\n📱 {phone}\n"
        "🛠️ {service}\n💰 {rate:,.0f} сомони\n📅 Опыт: {experience} лет"
    ),
}

# ─────────────────────────────────────────────────────────────────────────────
_EN: dict[str, str | list] = {
    "choose_language": "🌐 Выберите язык / Choose language / Забонро интихоб кунед:",
    "welcome": (
        "👋 <b>Welcome to UstoGo!</b>\n\n"
        "We connect you with <b>verified local masters</b> — "
        "electricians, plumbers, and other specialists.\n\n"
        "🔹 <b>Customers</b> — submit a request and a qualified master will contact you.\n"
        "🔹 <b>Masters</b> — register and start receiving orders.\n\n"
        "No middlemen. Let's start!"
    ),
    "welcome_back_customer": "👋 Welcome back, <b>{name}</b>!",
    "welcome_back_master":   "👋 Welcome back, <b>{name}</b>!",
    "btn_i_need_master": "🔍 I need a master",
    "btn_i_am_master":   "🛠️ I am a master",
    "btn_find_master":   "🔍 Find a Master",
    "btn_my_requests":   "📋 My Requests",
    "btn_my_jobs":       "💼 My Jobs",
    "btn_toggle_status": "🔄 Toggle Status",
    "btn_profile":       "👤 Profile",
    "btn_help":          "❓ Help",
    "btn_confirm":       "✅ Confirm",
    "btn_cancel_action": "❌ Cancel",
    "btn_back":          "⬅️ Back",
    "btn_done":          "✔️ Done",
    "btn_other_service": "📋 Other",
    "btn_accept":        "✅ Accept",
    "btn_accept_job":    "✅ Accept Job",
    "btn_approve_master":"✅ Confirm Master",
    "btn_reject_master": "❌ Reject",
    "btn_mark_complete": "✅ Mark as Complete",
    "btn_leave_review":  "⭐ Leave a Review",
    "btn_write_to":      "💬 Write to {name}",
    "btn_write_to_client":"💬 Write to Customer",
    "btn_write_to_master":"💬 Write to Master",
    "urgency_asap":      "🔴 Urgent",
    "urgency_today":     "🟠 Today",
    "urgency_this_week": "🟡 This week",
    "urgency_flexible":  "🟢 Not urgent",
    "svc_plumbing":   "🚿 Plumbing",
    "svc_electrical": "💡 Electrical",
    "svc_furniture":  "🪚 Furniture",
    "svc_finishing":  "🧱 Finishing Works",
    "svc_mounting":   "🪜 Mounting & Fixing",
    "svc_appliances": "📺 Appliances",
    "svc_moving":     "🚚 Moving",
    "svc_heating":    "🌡️ Heating",
    "svc_gas":        "🔥 Gas",
    "svc_outdoor":    "🌳 Yard / Private House",
    "svc_other":      "📋 Other",
    "pricing_note": (
        "📌 <b>Standard rates:</b>  "
        "Callout — 20–50 som  •  Min. order — 80–120 som  •  Consultation — free / 20 som"
    ),
    "ask_service": "Let's find you the right specialist! 🔎\n\n<b>What service do you need?</b>",
    "ask_service_other":    "Please describe the service you need:",
    "service_other_recorded": (
        "Got it — <b>{detail}</b>.\n\n"
        "📍 <b>Select your city</b> or type your address:"
    ),
    "ask_subservice":  "{label}\n{pricing}\n\n<b>Select the type of work:</b>",
    "city_and_urgency":"📍 City: <b>{city}</b>\n\n⏰ <b>How urgent is this?</b>",
    "ask_urgency":     "⏰ <b>How urgent is this?</b>",
    "ask_name":        "👤 <b>What is your name?</b>",
    "ask_phone":       "📱 <b>Please enter your contact phone number:</b>",
    "request_summary": (
        "📋 <b>Your Request</b>\n"
        "─────────────────────\n"
        "🏷️ Service: <b>{service}</b>\n"
        "📍 Address: <b>{location}</b>\n"
        "⏰ Urgency: {urgency}\n"
        "👤 Name: {name}\n"
        "📱 Phone: {phone}\n"
        "─────────────────────\n\n"
        "Is everything correct?"
    ),
    "request_cancelled": "❌ Request cancelled. Use /start to begin again.",
    "request_submitted": (
        "✅ <b>Request submitted!</b>\n\n"
        "We are already notifying masters in your area. "
        "A qualified specialist will contact you.\n\n"
        "📱 Keep your phone nearby!\n\n"
        "Thank you for choosing UstoGo! 🙏"
    ),
    "available_masters_header": "👷 Available masters for «{service}»:\n",
    "master_card": "👤 {name}\n💰 {rate:,.0f} som  ·  {rating}\n📱 {phone}",
    "rating_new":  "New",
    "no_masters_found": (
        "📭 No available masters for «{service}» in {location} right now, "
        "but your request is saved. "
        "We will notify you as soon as someone becomes available!"
    ),
    "use_buttons_below": "Use the buttons below for quick access:",
    "ask_master_name": "Great — let's register you! 💼\n\n<b>What is your full name?</b>",
    "master_greeting": (
        "Nice to meet you, <b>{name}</b>! 🤝\n\n"
        "📍 <b>What city do you work in?</b>\n"
        "<i>Choose a city or type manually:</i>"
    ),
    "city_and_ask_phone": "📍 City: <b>{city}</b>\n\n📱 <b>Your contact phone number:</b>",
    "ask_master_phone":   "📱 <b>Your contact phone number:</b>",
    "ask_master_service": "🛠️ <b>Select your specialization:</b>\n\n{pricing}",
    "market_rates":       "<b>Market rates for this category:</b>\n{lines}",
    "ask_master_rate":    "💰 <b>Enter your average call-out price (som):</b>",
    "invalid_rate":       "⚠️ Please enter a valid number (e.g. 50):",
    "ask_master_experience": "📅 <b>How many years of experience do you have?</b>",
    "invalid_experience":    "⚠️ Please enter a valid number (e.g. 5):",
    "ask_master_description":"✍️ <b>Write a short description of your experience:</b>",
    "master_profile_summary": (
        "📋 <b>Your Profile</b>\n"
        "─────────────────────\n"
        "👤 Name: <b>{name}</b>\n"
        "📍 City: <b>{location}</b>\n"
        "📱 Phone: {phone}\n"
        "🛠️ Service: {service}\n"
        "💰 Price: {rate:,.0f} som\n"
        "📅 Experience: {experience} years\n"
        "✍️ About: {description}\n"
        "─────────────────────\n\n"
        "Is everything correct?"
    ),
    "registration_cancelled": "❌ Registration cancelled. Use /start to begin again.",
    "master_registered": (
        "🎉 <b>Registration complete!</b>\n\n"
        "Welcome, {name}! You are now visible to customers in <b>{location}</b>.\n\n"
        "📌 You will receive notifications about new orders.\n\n"
        "Use /myjobs to view orders.\n\nGood luck! 💪"
    ),
    "notify_master_new_request": (
        "🔔 New request!\n\n"
        "🏷️ Service: {service}\n"
        "📍 Address: {location}\n"
        "⏰ Urgency: {urgency}\n"
        "📝 Description: {description}\n"
        "👤 Customer: {customer_name}\n\n"
        "Interested? Tap the button below."
    ),
    "notify_client_new_master": (
        "🔔 <b>A new master has registered!</b>\n\n"
        "For your request <b>#{req_id}</b> ({service}), "
        "a new specialist registered in <b>{location}</b>.\n\n"
        "Stay tuned — the master may respond to your request."
    ),
    "notify_master_waiting_jobs": (
        "📋 There are <b>{count} open {noun}</b> "
        "in your city for «{service}»!\n"
        "Use /myjobs to view and accept them."
    ),
    "accept_toast": "✅ Job accepted!",
    "master_accepted_message": (
        "✅ You accepted the job!\n\n"
        "👤 Customer: {customer_name}\n\n"
        "The customer will be notified and can confirm or reject you.\n"
        "The customer's phone number will be available after confirmation."
    ),
    "notify_client_master_responded": (
        "🎉 A master responded to your request!\n\n"
        "👤 {master_name}\n"
        "🛠️ {service}\n"
        "⭐ Rating: {rating}/5 ({rating_count} reviews)\n"
        "💰 Rate: {rate:,.0f} som\n"
        "📱 Phone: {phone}\n\n"
        "Write to the master, clarify details, then confirm or reject."
    ),
    "client_approved_master": (
        "✅ <b>Great!</b> You confirmed the master.\n\n"
        "👷 <b>{master_name}</b>\n"
        "📱 {phone}\n\n"
        "The master will contact you to clarify the details.\n"
        "After the work is done, use /myrequests to mark the order as complete and leave a review."
    ),
    "master_data_not_found": "⚠️ Could not find master data.",
    "notify_master_approved": (
        "👍 The customer confirmed your application!\n\n"
        "👤 Customer: {customer_name}\n"
        "📋 Request #{req_id}\n"
        "📱 Phone: {phone}\n\n"
        "Contact the customer and discuss the details."
    ),
    "client_rejected_master": (
        "🔄 <b>Master rejected.</b>\n\n"
        "Your request is open again — we are looking for another specialist. "
        "You will be notified when someone responds."
    ),
    "notify_master_rejected": (
        "😔 Unfortunately, the customer rejected your application "
        "for request #{req_id}.\n\n"
        "Don't be discouraged — new orders will appear soon!"
    ),
    "request_not_relevant": "⚠️ This request is no longer relevant.",
    "not_a_master": (
        "❌ The /myjobs command is for masters only.\n\n"
        "You are registered as a customer. "
        "Use /myrequests to view your requests."
    ),
    "not_registered":  "You are not registered. Use /start to register.",
    "no_open_jobs":    "📭 There are no open orders in your area right now. Check back later!",
    "job_card": (
        "🔔 <b>Request #{req_id}</b>\n"
        "🏷️ {service}\n"
        "📍 {location}\n"
        "⏰ {urgency}\n"
        "📝 {description}\n"
    ),
    "no_requests":      "You have no requests yet. Use /start to create one.",
    "status_open":      "🟡 Open",
    "status_accepted":  "🟢 Accepted",
    "status_completed": "✅ Completed",
    "request_card": (
        "📋 <b>Request #{req_id}</b>\n"
        "🏷️ {service} · {status}\n"
        "📍 {location}\n"
        "📝 {description}\n"
    ),
    "request_card_master": "\n👷 Master: {master_link} (⭐ {rating}/5)\n📱 {phone}\n",
    "job_completed": (
        "✅ <b>Order marked as complete!</b>\n\n"
        "Would you like to leave a review?\n"
        "Use /myrequests to see your requests and leave a review."
    ),
    "job_complete_error": "⚠️ Could not update the request.",
    "ask_rating":   "⭐ <b>Rate the master (1-5 stars):</b>",
    "rating_given": "You gave <b>{stars}</b>.\n\n💬 <b>Leave a comment (or type \"skip\"):</b>",
    "skip_words":   ["skip", "пропустить", "гузаред"],
    "review_saved": "🙏 <b>Thank you for your review!</b> It helps other customers and motivates masters.",
    "review_error": "⚠️ Could not save the review.",
    "not_a_master_avail": (
        "❌ The /availability command is for masters only.\n\n"
        "You are registered as a customer. Use /start to find a master."
    ),
    "not_registered_avail": "You are not registered as a master. Use /start to register.",
    "status_available":   "🟢 Available",
    "status_unavailable": "🔴 Unavailable",
    "availability_updated": "Your status updated: <b>{status}</b>",
    "master_profile": (
        "👷 <b>Your Master Profile</b>\n"
        "─────────────────────\n"
        "👤 {name}\n"
        "📍 {location}\n"
        "📱 {phone}\n"
        "🛠️ {services}\n"
        "💰 {rate:,.0f} som / call\n"
        "📅 Experience: {experience} years\n"
        "⭐ {rating}/5 ({rating_count} reviews)\n"
        "Status: {status}\n"
        "─────────────────────\n"
        "\nUse /availability to change your status."
    ),
    "client_profile": (
        "👤 <b>Your Customer Profile</b>\n"
        "─────────────────────\n"
        "👤 {name}\n"
        "📍 {location}\n"
        "📱 {phone}\n"
        "─────────────────────\n"
        "\nUse /myrequests to view your requests."
    ),
    "not_registered_profile": "You are not registered yet. Use /start to begin!",
    "help_text": (
        "📖 <b>UstoGo Commands</b>\n\n"
        "/start — Start over / create a new request\n"
        "/profile — View your profile\n"
        "/myrequests — Your requests (customers)\n"
        "/myjobs — Open orders (masters)\n"
        "/availability — Change availability status (masters)\n"
        "/help — Show this message\n"
    ),
    "operation_cancelled": "Operation cancelled. Use /start to begin again.",

    # ── Hardcoded strings moved from bot.py (§9.7) ───────────────────────────
    "ask_city": "Select your city or type your address:",
    "err_not_master_accept": "You are not registered as a master.",
    "err_already_taken": "This order is already taken.",
    "err_accept_failed": "Could not accept the order.",

    # ── Input validation (§1.5) ───────────────────────────────────────────────
    "invalid_phone": (
        "⚠️ Invalid phone format. Please enter your number as:\n"
        "+992XXXXXXXXX or 9XXXXXXXX (9 digits)"
    ),
    "invalid_name": "⚠️ Please enter a valid name (2–100 characters, no digits only).",

    # ── Cancel request (§1.3) ─────────────────────────────────────────────────
    "btn_cancel_request": "❌ Cancel Request",
    "request_cancelled_by_user": "✅ Request #{req_id} cancelled.",
    "request_cancel_error": "⚠️ Could not cancel the request (it may already be accepted or cancelled).",
    "status_cancelled": "❌ Cancelled",

    # ── Conversation fallback (§1.4) ──────────────────────────────────────────
    "conversation_fallback": (
        "🤔 I didn't understand that. Please use the buttons above or enter "
        "the expected value. Type /cancel to cancel the current operation."
    ),
    "conversation_timeout": "⏰ Session timed out. Use /start to begin again.",

    # ── Multi-service for masters (§1.2) ──────────────────────────────────────
    "ask_master_services_multi": (
        "🛠️ <b>Select all your specializations</b> (multiple allowed).\n"
        "Press ✔️ Done when finished.\n\n{pricing}"
    ),
    "master_no_services_selected": "⚠️ Please select at least one specialization.",
    "master_profile_summary_multi": (
        "📋 <b>Your Profile</b>\n"
        "─────────────────────\n"
        "👤 Name: <b>{name}</b>\n"
        "📍 City: <b>{location}</b>\n"
        "📱 Phone: {phone}\n"
        "🛠️ Services: {services}\n"
        "💰 Price: {rate:,.0f} som\n"
        "📅 Experience: {experience} years\n"
        "✍️ About: {description}\n"
        "─────────────────────\n\n"
        "Is everything correct?"
    ),

    # Admin strings intentionally same as Russian
    "admin_new_request":    _RU["admin_new_request"],   # type: ignore[index]
    "admin_master_accepted":_RU["admin_master_accepted"],
    "admin_client_rejected":_RU["admin_client_rejected"],
    "admin_new_master":     _RU["admin_new_master"],
}

# ─────────────────────────────────────────────────────────────────────────────
_TJ: dict[str, str | list] = {
    "choose_language": "🌐 Выберите язык / Choose language / Забонро интихоб кунед:",
    "welcome": (
        "👋 <b>Хуш омадед ба UstoGo!</b>\n\n"
        "Мо шуморо бо <b>устоҳои маҳаллии боэътимод</b> — "
        "барқчиён, сантехникҳо ва дигар мутахассисон мепайвандем.\n\n"
        "🔹 <b>Муштариён</b> — дархост гузоред, устои баландихтисос бо шумо тамос мегирад.\n"
        "🔹 <b>Устоҳо</b> — сабтном шавед ва фармоишҳо қабул кунед.\n\n"
        "Бе воситачӣ. Оғоз мекунем!"
    ),
    "welcome_back_customer": "👋 Хуш омадед, <b>{name}</b>!",
    "welcome_back_master":   "👋 Хуш омадед, <b>{name}</b>!",
    "btn_i_need_master": "🔍 Ба ман Усто лозим",
    "btn_i_am_master":   "🛠️ Ман Усто",
    "btn_find_master":   "🔍 Ёфтани Усто",
    "btn_my_requests":   "📋 Дархостҳои ман",
    "btn_my_jobs":       "💼 Фармоишҳои ман",
    "btn_toggle_status": "🔄 Тағйири ҳолат",
    "btn_profile":       "👤 Профил",
    "btn_help":          "❓ Кӯмак",
    "btn_confirm":       "✅ Тасдиқ",
    "btn_cancel_action": "❌ Бекор кардан",
    "btn_back":          "⬅️ Бозгашт",
    "btn_done":          "✔️ Тайёр",
    "btn_other_service": "📋 Дигар",
    "btn_accept":        "✅ Қабул",
    "btn_accept_job":    "✅ Қабул кардани фармоиш",
    "btn_approve_master":"✅ Тасдиқи Усто",
    "btn_reject_master": "❌ Рад кардан",
    "btn_mark_complete": "✅ Қайди иҷрошуда",
    "btn_leave_review":  "⭐ Гузоштани баҳо",
    "btn_write_to":      "💬 Навиштан ба {name}",
    "btn_write_to_client":"💬 Навиштан ба муштарӣ",
    "btn_write_to_master":"💬 Навиштан ба уста",
    "urgency_asap":      "🔴 Фаврӣ",
    "urgency_today":     "🟠 Имрӯз",
    "urgency_this_week": "🟡 Ин ҳафта",
    "urgency_flexible":  "🟢 Бесаросема",
    "svc_plumbing":   "🚿 Сантехника",
    "svc_electrical": "💡 Барқ",
    "svc_furniture":  "🪚 Мебел",
    "svc_finishing":  "🧱 Корҳои таъмир",
    "svc_mounting":   "🪜 Насб ва мустаҳкамкунӣ",
    "svc_appliances": "📺 Техника",
    "svc_moving":     "🚚 Кӯчкунӣ",
    "svc_heating":    "🌡️ Гармидиҳӣ",
    "svc_gas":        "🔥 Газ",
    "svc_outdoor":    "🌳 Ҳавлӣ / Хонаи шахсӣ",
    "svc_other":      "📋 Дигар",
    "pricing_note": (
        "📌 <b>Тарифҳои стандартӣ:</b>  "
        "Хуруҷ — 20–50 сом  •  Фармоиши ҳадди ақал — 80–120 сом  •  Машварат — ройгон/20 сом"
    ),
    "ask_service": "Биёед мутахассиси дурустро ёбем! 🔎\n\n<b>Кадом хидматро мехоҳед?</b>",
    "ask_service_other":    "Хидматеро, ки лозим доред, нависед:",
    "service_other_recorded": (
        "Қайд кардам — <b>{detail}</b>.\n\n"
        "📍 <b>Шаҳри худро интихоб кунед</b> ё суроғаро дастӣ нависед:"
    ),
    "ask_subservice":  "{label}\n{pricing}\n\n<b>Намуди корро интихоб кунед:</b>",
    "city_and_urgency":"📍 Шаҳр: <b>{city}</b>\n\n⏰ <b>Чӣ қадар фаврӣ аст?</b>",
    "ask_urgency":     "⏰ <b>Чӣ қадар фаврӣ аст?</b>",
    "ask_name":        "👤 <b>Номи шумо чист?</b>",
    "ask_phone":       "📱 <b>Рақами телефони тамосии худро нависед:</b>",
    "request_summary": (
        "📋 <b>Дархости шумо</b>\n"
        "─────────────────────\n"
        "🏷️ Хидмат: <b>{service}</b>\n"
        "📍 Суроға: <b>{location}</b>\n"
        "⏰ Фавриват: {urgency}\n"
        "👤 Ном: {name}\n"
        "📱 Телефон: {phone}\n"
        "─────────────────────\n\n"
        "Ҳама чиз дуруст аст?"
    ),
    "request_cancelled": "❌ Дархост бекор карда шуд. Барои оғоз /start-ро истифода баред.",
    "request_submitted": (
        "✅ <b>Дархост фиристода шуд!</b>\n\n"
        "Мо аллакай устоҳои атрофро огоҳ мекунем. "
        "Мутахассиси баландихтисос бо шумо тамос мегирад.\n\n"
        "📱 Телефонатонро дар даст нигоҳ доред!\n\n"
        "Ташаккур, ки UstoGo-ро интихоб кардед! 🙏"
    ),
    "available_masters_header": "👷 Устоҳои дастрас барои «{service}»:\n",
    "master_card": "👤 {name}\n💰 {rate:,.0f} сомонӣ  ·  {rating}\n📱 {phone}",
    "rating_new":  "Нав",
    "no_masters_found": (
        "📭 Ҳоло барои «{service}» дар {location} устои дастрас нест, "
        "аммо дархости шумо сабт шуд. "
        "Ҳангоми дастрас шудани касе, мо огоҳ мекунем!"
    ),
    "use_buttons_below": "Барои дастрасии зуд тугмаҳои зеринро истифода баред:",
    "ask_master_name": "Аъло — биёед шуморо сабтном кунем! 💼\n\n<b>Номи пурраи шумо чист?</b>",
    "master_greeting": (
        "Хурсандам аз шинохтанатон, <b>{name}</b>! 🤝\n\n"
        "📍 <b>Дар кадом шаҳр кор мекунед?</b>\n"
        "<i>Шаҳрро интихоб кунед ё дастӣ нависед:</i>"
    ),
    "city_and_ask_phone": "📍 Шаҳр: <b>{city}</b>\n\n📱 <b>Рақами телефони тамосии шумо:</b>",
    "ask_master_phone":   "📱 <b>Рақами телефони тамосии шумо:</b>",
    "ask_master_service": "🛠️ <b>Ихтисоси худро интихоб кунед:</b>\n\n{pricing}",
    "market_rates":       "<b>Нархҳои бозор барои ин категория:</b>\n{lines}",
    "ask_master_rate":    "💰 <b>Нархи миёнаи хуруҷи худро нависед (сомонӣ):</b>",
    "invalid_rate":       "⚠️ Рақами дурустро нависед (масалан 50):",
    "ask_master_experience": "📅 <b>Чанд сол таҷриба доред?</b>",
    "invalid_experience":    "⚠️ Рақами дурустро нависед (масалан 5):",
    "ask_master_description":"✍️ <b>Тавсифи кӯтоҳи таҷрибаи худро нависед:</b>",
    "master_profile_summary": (
        "📋 <b>Профили шумо</b>\n"
        "─────────────────────\n"
        "👤 Ном: <b>{name}</b>\n"
        "📍 Шаҳр: <b>{location}</b>\n"
        "📱 Телефон: {phone}\n"
        "🛠️ Хидмат: {service}\n"
        "💰 Нарх: {rate:,.0f} сомонӣ\n"
        "📅 Таҷриба: {experience} сол\n"
        "✍️ Дар бораи худ: {description}\n"
        "─────────────────────\n\n"
        "Ҳама чиз дуруст аст?"
    ),
    "registration_cancelled": "❌ Сабтном бекор карда шуд. Барои оғоз /start-ро истифода баред.",
    "master_registered": (
        "🎉 <b>Сабтном анҷом ёфт!</b>\n\n"
        "Хуш омадед, {name}! Акнун шумо барои муштариёни шаҳри <b>{location}</b> намоёнед.\n\n"
        "📌 Дар бораи фармоишҳои нав огоҳӣ мегиред.\n\n"
        "Барои дидани фармоишҳо /myjobs-ро истифода баред.\n\nМуваффақ бошед! 💪"
    ),
    "notify_master_new_request": (
        "🔔 Дархости нав!\n\n"
        "🏷️ Хидмат: {service}\n"
        "📍 Суроға: {location}\n"
        "⏰ Фавриват: {urgency}\n"
        "📝 Тавсиф: {description}\n"
        "👤 Муштарӣ: {customer_name}\n\n"
        "Шавқатманд? Тугмаи зеринро пахш кунед."
    ),
    "notify_client_new_master": (
        "🔔 <b>Устои нав сабтном шуд!</b>\n\n"
        "Барои дархости <b>#{req_id}</b> ({service}), "
        "мутахассиси нав дар шаҳри <b>{location}</b> сабтном шуд.\n\n"
        "Мунтазир бошед — уста метавонад ба дархости шумо ҷавоб диҳад."
    ),
    "notify_master_waiting_jobs": (
        "📋 Дар шаҳри шумо <b>{count} {noun}</b> "
        "барои «{service}» мавҷуд аст!\n"
        "Барои дидан ва қабул кардан /myjobs-ро истифода баред."
    ),
    "accept_toast": "✅ Фармоиш қабул шуд!",
    "master_accepted_message": (
        "✅ Шумо фармоишро қабул кардед!\n\n"
        "👤 Муштарӣ: {customer_name}\n\n"
        "Муштарӣ огоҳ мешавад ва метавонад шуморо тасдиқ ё рад кунад.\n"
        "Рақами телефони муштарӣ пас аз тасдиқ дастрас мешавад."
    ),
    "notify_client_master_responded": (
        "🎉 Уста ба дархости шумо ҷавоб дод!\n\n"
        "👤 {master_name}\n"
        "🛠️ {service}\n"
        "⭐ Рейтинг: {rating}/5 ({rating_count} баҳо)\n"
        "💰 Нарх: {rate:,.0f} сомонӣ\n"
        "📱 Телефон: {phone}\n\n"
        "Ба уста нависед, тафсилотро равшан кунед, сипас тасдиқ ё рад кунед."
    ),
    "client_approved_master": (
        "✅ <b>Аъло!</b> Шумо устаро тасдиқ кардед.\n\n"
        "👷 <b>{master_name}</b>\n"
        "📱 {phone}\n\n"
        "Уста бо шумо тамос мегирад то тафсилотро равшан кунад.\n"
        "Пас аз иҷрои кор, /myrequests-ро барои қайди анҷомёфта ва гузоштани баҳо истифода баред."
    ),
    "master_data_not_found": "⚠️ Маълумоти уста ёфт нашуд.",
    "notify_master_approved": (
        "👍 Муштарӣ номзадии шуморо тасдиқ кард!\n\n"
        "👤 Муштарӣ: {customer_name}\n"
        "📋 Дархост #{req_id}\n"
        "📱 Телефон: {phone}\n\n"
        "Бо муштарӣ тамос гиред ва тафсилотро муҳокима кунед."
    ),
    "client_rejected_master": (
        "🔄 <b>Уста рад карда шуд.</b>\n\n"
        "Дархости шумо боз кушода аст — мо мутахассиси дигарро мекобем. "
        "Ҳангоми ҷавоби касе, шумо огоҳ мешавед."
    ),
    "notify_master_rejected": (
        "😔 Мутаассифона, муштарӣ номзадии шуморо рад кард "
        "барои дархости #{req_id}.\n\n"
        "Дилгир нашавед — фармоишҳои нав зуд пайдо мешаванд!"
    ),
    "request_not_relevant": "⚠️ Ин дархост дигар актуалӣ нест.",
    "not_a_master": (
        "❌ Фармони /myjobs танҳо барои устоҳо дастрас аст.\n\n"
        "Шумо ҳамчун муштарӣ сабтном шудаед. "
        "Барои дидани дархостҳо /myrequests-ро истифода баред."
    ),
    "not_registered":  "Шумо сабтном нашудаед. Барои сабтном /start-ро истифода баред.",
    "no_open_jobs":    "📭 Ҳоло дар минтақаи шумо фармоиши кушода нест. Баъдтар тафтиш кунед!",
    "job_card": (
        "🔔 <b>Дархост #{req_id}</b>\n"
        "🏷️ {service}\n"
        "📍 {location}\n"
        "⏰ {urgency}\n"
        "📝 {description}\n"
    ),
    "no_requests":      "Шумо ҳанӯз дархост надоред. Барои эҷод /start-ро истифода баред.",
    "status_open":      "🟡 Кушода",
    "status_accepted":  "🟢 Қабул шуд",
    "status_completed": "✅ Иҷро шуд",
    "request_card": (
        "📋 <b>Дархост #{req_id}</b>\n"
        "🏷️ {service} · {status}\n"
        "📍 {location}\n"
        "📝 {description}\n"
    ),
    "request_card_master": "\n👷 Уста: {master_link} (⭐ {rating}/5)\n📱 {phone}\n",
    "job_completed": (
        "✅ <b>Фармоиш иҷрошуда қайд шуд!</b>\n\n"
        "Мехоҳед ба уста баҳо гузоред?\n"
        "Барои дидани дархостҳо ва гузоштани баҳо /myrequests-ро истифода баред."
    ),
    "job_complete_error": "⚠️ Дархостро навсозӣ кардан мумкин набуд.",
    "ask_rating":   "⭐ <b>Устаро баҳо гузоред (1-5 ситора):</b>",
    "rating_given": "Шумо <b>{stars}</b> додед.\n\n💬 <b>Шарҳ нависед (ё «гузаред» нависед):</b>",
    "skip_words":   ["гузаред", "skip", "пропустить"],
    "review_saved": "🙏 <b>Ташаккур барои баҳои шумо!</b> Ин ба муштариёни дигар кӯмак мекунад.",
    "review_error": "⚠️ Баҳоро сабт кардан мумкин набуд.",
    "not_a_master_avail": (
        "❌ Фармони /availability танҳо барои устоҳо дастрас аст.\n\n"
        "Шумо ҳамчун муштарӣ сабтном шудаед. Барои ёфтани уста /start-ро истифода баред."
    ),
    "not_registered_avail": "Шумо ҳамчун уста сабтном нашудаед. Барои сабтном /start-ро истифода баред.",
    "status_available":   "🟢 Дастрас",
    "status_unavailable": "🔴 Дастрас нест",
    "availability_updated": "Ҳолати шумо навсозӣ шуд: <b>{status}</b>",
    "master_profile": (
        "👷 <b>Профили устои шумо</b>\n"
        "─────────────────────\n"
        "👤 {name}\n"
        "📍 {location}\n"
        "📱 {phone}\n"
        "🛠️ {services}\n"
        "💰 {rate:,.0f} сомонӣ/хуруҷ\n"
        "📅 Таҷриба: {experience} сол\n"
        "⭐ {rating}/5 ({rating_count} баҳо)\n"
        "Ҳолат: {status}\n"
        "─────────────────────\n"
        "\nБарои тағйири ҳолат /availability-ро истифода баред."
    ),
    "client_profile": (
        "👤 <b>Профили муштарии шумо</b>\n"
        "─────────────────────\n"
        "👤 {name}\n"
        "📍 {location}\n"
        "📱 {phone}\n"
        "─────────────────────\n"
        "\nБарои дидани дархостҳо /myrequests-ро истифода баред."
    ),
    "not_registered_profile": "Шумо ҳанӯз сабтном нашудаед. Барои оғоз /start-ро истифода баред!",
    "help_text": (
        "📖 <b>Фармонҳои UstoGo</b>\n\n"
        "/start — Аз нав оғоз кардан / дархост эҷод кардан\n"
        "/profile — Профили худро дидан\n"
        "/myrequests — Дархостҳои шумо (муштариён)\n"
        "/myjobs — Фармоишҳои кушода (устоҳо)\n"
        "/availability — Тағйири ҳолати дастрасӣ (устоҳо)\n"
        "/help — Нишон додани ин паём\n"
    ),
    "operation_cancelled": "Амалиёт бекор карда шуд. Барои оғоз /start-ро истифода баред.",

    # ── Hardcoded strings moved from bot.py (§9.7) ───────────────────────────
    "ask_city": "Шаҳри худро интихоб кунед ё суроғаро дастӣ нависед:",
    "err_not_master_accept": "Шумо ҳамчун уста сабтном нашудаед.",
    "err_already_taken": "Ин фармоиш аллакай қабул шудааст.",
    "err_accept_failed": "Фармоишро қабул кардан мумкин набуд.",

    # ── Input validation (§1.5) ───────────────────────────────────────────────
    "invalid_phone": (
        "⚠️ Формати рақам нодуруст. Рақамро дар формати зерин нависед:\n"
        "+992XXXXXXXXX ё 9XXXXXXXX (9 рақам)"
    ),
    "invalid_name": "⚠️ Лутфан номи дурустро нависед (2–100 аломат, на танҳо рақамҳо).",

    # ── Cancel request (§1.3) ─────────────────────────────────────────────────
    "btn_cancel_request": "❌ Бекор кардани дархост",
    "request_cancelled_by_user": "✅ Дархост #{req_id} бекор карда шуд.",
    "request_cancel_error": "⚠️ Дархостро бекор кардан мумкин набуд (он аллакай қабул ё бекор шудааст).",
    "status_cancelled": "❌ Бекор шуд",

    # ── Conversation fallback (§1.4) ──────────────────────────────────────────
    "conversation_fallback": (
        "🤔 Нафаҳмидам. Лутфан тугмаҳои болоро истифода баред ё қимати "
        "интизорро нависед. Барои бекор кардан /cancel-ро нависед."
    ),
    "conversation_timeout": "⏰ Сессия ба итмом расид. Барои оғоз /start-ро истифода баред.",

    # ── Multi-service for masters (§1.2) ──────────────────────────────────────
    "ask_master_services_multi": (
        "🛠️ <b>Ҳамаи ихтисосҳои худро интихоб кунед</b> (якчанд мумкин аст).\n"
        "Пас аз анҷом ✔️ Тайёр-ро пахш кунед.\n\n{pricing}"
    ),
    "master_no_services_selected": "⚠️ Ақаллан як ихтисосро интихоб кунед.",
    "master_profile_summary_multi": (
        "📋 <b>Профили шумо</b>\n"
        "─────────────────────\n"
        "👤 Ном: <b>{name}</b>\n"
        "📍 Шаҳр: <b>{location}</b>\n"
        "📱 Телефон: {phone}\n"
        "🛠️ Хидматҳо: {services}\n"
        "💰 Нарх: {rate:,.0f} сомонӣ\n"
        "📅 Таҷриба: {experience} сол\n"
        "✍️ Дар бораи худ: {description}\n"
        "─────────────────────\n\n"
        "Ҳама чиз дуруст аст?"
    ),

    # Admin strings always Russian
    "admin_new_request":    _RU["admin_new_request"],   # type: ignore[index]
    "admin_master_accepted":_RU["admin_master_accepted"],
    "admin_client_rejected":_RU["admin_client_rejected"],
    "admin_new_master":     _RU["admin_new_master"],
}

# ── Public API ────────────────────────────────────────────────────────────────

STRINGS: dict[str, dict] = {"ru": _RU, "en": _EN, "tj": _TJ}


def t(key: str, lang: str = "ru", **kwargs) -> str:
    """Look up a translated string and optionally format it with keyword args."""
    text = STRINGS.get(lang, _RU).get(key) or _RU.get(key, key)
    if not isinstance(text, str):
        # e.g. skip_words list — callers should access via STRINGS directly
        return key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text

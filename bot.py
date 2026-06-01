import html
import logging
import re
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, BotCommand,
)
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    ConversationHandler, MessageHandler, filters, ContextTypes,
    PicklePersistence,
)
from config import (
    BOT_TOKEN, ADMIN_CHAT_ID, SERVICE_CATEGORIES, URGENCY_LEVELS,
    TAJIKISTAN_CITIES,
)
from strings import t, sub_name, plural_jobs, STRINGS
import database as db

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Conversation states ───────────────────────────────────────────────────────
(C_SERVICE, C_SERVICE_OTHER, C_SUBSERVICE, C_LOCATION, C_DESCRIPTION,
 C_URGENCY, C_NAME, C_PHONE, C_CONFIRM) = range(9)

(M_NAME, M_LOCATION, M_PHONE, M_SERVICES, M_SERVICES_DONE,
 M_HOURLY_RATE, M_EXPERIENCE, M_DESCRIPTION, M_CONFIRM) = range(20, 29)

(R_SELECT, R_RATING, R_COMMENT) = range(40, 43)

LANGS = ("ru", "en", "tj")

# ── Reply keyboard button texts (all langs, for text filters) ─────────────────
_ALL_FIND_MASTER   = [t("btn_find_master",   l) for l in LANGS]
_ALL_MY_REQUESTS   = [t("btn_my_requests",   l) for l in LANGS]
_ALL_MY_JOBS       = [t("btn_my_jobs",       l) for l in LANGS]
_ALL_TOGGLE_STATUS = [t("btn_toggle_status", l) for l in LANGS]
_ALL_PROFILE       = [t("btn_profile",       l) for l in LANGS]
_ALL_HELP          = [t("btn_help",          l) for l in LANGS]


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_lang(context: ContextTypes.DEFAULT_TYPE,
             user_id: int | None = None) -> str:
    """Return language stored in user_data, falling back to DB then 'ru'."""
    lang = context.user_data.get("lang")
    if not lang and user_id:
        lang = db.get_user_lang(user_id)
        context.user_data["lang"] = lang
    return lang or "ru"


def service_label(key: str, lang: str = "ru") -> str:
    return t(f"svc_{key}", lang)


def rating_str(master: dict, lang: str) -> str:
    if master["rating_count"] > 0:
        return f"⭐ {master['rating']}/5"
    return t("rating_new", lang)


def client_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton(t("btn_find_master", lang)),
         KeyboardButton(t("btn_my_requests", lang))],
        [KeyboardButton(t("btn_profile", lang)),
         KeyboardButton(t("btn_help", lang))],
    ], resize_keyboard=True)


def master_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton(t("btn_my_jobs", lang)),
         KeyboardButton(t("btn_toggle_status", lang))],
        [KeyboardButton(t("btn_profile", lang)),
         KeyboardButton(t("btn_help", lang))],
    ], resize_keyboard=True)


def build_service_keyboard(lang: str = "ru", selected: list[str] | None = None,
                           multi: bool = False, show_other: bool = True):
    selected = selected or []
    buttons = []
    for key, _ in SERVICE_CATEGORIES.items():
        if key == "other":
            continue
        label = t(f"svc_{key}", lang)
        check = " ✅" if key in selected else ""
        buttons.append([InlineKeyboardButton(f"{label}{check}",
                                             callback_data=f"svc_{key}")])
    if multi:
        buttons.append([InlineKeyboardButton(t("btn_done", lang),
                                             callback_data="svc_done")])
    elif show_other:
        buttons.append([InlineKeyboardButton(t("btn_other_service", lang),
                                             callback_data="svc_other")])
    return InlineKeyboardMarkup(buttons)


def build_subservice_keyboard(category_key: str, lang: str = "ru",
                              for_master: bool = False):
    items = SERVICE_CATEGORIES[category_key]["items"]
    prefix = "msub" if for_master else "sub"
    buttons = [
        [InlineKeyboardButton(
            f"{sub_name(category_key, i, lang)}  —  {price}",
            callback_data=f"{prefix}_{category_key}_{i}",
        )]
        for i, (_, price) in enumerate(items)
    ]
    if for_master:
        buttons.append([InlineKeyboardButton(t("btn_back", lang),
                                             callback_data="msub_back")])
    else:
        buttons.append([
            InlineKeyboardButton(t("btn_back", lang),  callback_data="sub_back"),
            InlineKeyboardButton(t("btn_other_service", lang), callback_data="svc_other"),
        ])
    return InlineKeyboardMarkup(buttons)


def build_city_keyboard(lang: str = "ru"):
    rows = []
    for i in range(0, len(TAJIKISTAN_CITIES), 2):
        city = TAJIKISTAN_CITIES[i]
        row = [InlineKeyboardButton(city.get(lang, city["ru"]),
                                    callback_data=f"city_{city['ru']}")]
        if i + 1 < len(TAJIKISTAN_CITIES):
            city2 = TAJIKISTAN_CITIES[i + 1]
            row.append(InlineKeyboardButton(city2.get(lang, city2["ru"]),
                                            callback_data=f"city_{city2['ru']}"))
        rows.append(row)
    return InlineKeyboardMarkup(rows)


def urgency_keyboard(lang: str = "ru"):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t(f"urgency_{key}", lang), callback_data=f"urg_{key}")]
        for key in URGENCY_LEVELS
    ])


def confirm_keyboard(prefix: str, lang: str = "ru"):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(t("btn_confirm", lang),
                             callback_data=f"{prefix}_yes"),
        InlineKeyboardButton(t("btn_cancel_action", lang),
                             callback_data=f"{prefix}_no"),
    ]])


def _tg_link(user_id: int, username: str | None, name: str) -> str:
    safe_name = html.escape(name)
    if username:
        return f'<a href="https://t.me/{username}">{safe_name}</a>'
    return f'<a href="tg://user?id={user_id}">{safe_name}</a>'


def normalize_city(raw: str) -> str:
    """Normalize a city string to its canonical Russian name from the keyboard.

    If the user typed a city name in any language, match it against
    TAJIKISTAN_CITIES and return the Russian canonical form. If no match,
    return the stripped input as-is (for free-text addresses).
    """
    stripped = raw.strip()
    lower = stripped.lower()
    for city in TAJIKISTAN_CITIES:
        for lang_key in ("ru", "en", "tj"):
            if city.get(lang_key, "").lower() == lower:
                return city["ru"]
    return stripped


_PHONE_RE = re.compile(
    r"^(?:\+992|992)?[0-9]{9}$"
)


def validate_phone(text: str) -> bool:
    """Check if phone looks like a valid Tajik number."""
    digits = re.sub(r"[\s\-\(\)]+", "", text.strip())
    return bool(_PHONE_RE.match(digits))


def validate_name(text: str) -> bool:
    """Reject empty, too short, too long, or digit-only names."""
    name = text.strip()
    if len(name) < 2 or len(name) > 100:
        return False
    if name.isdigit():
        return False
    return True


def _tg_url(user_id: int, username: str | None) -> str:
    if username:
        return f"https://t.me/{username}"
    return f"tg://user?id={user_id}"


# ── Admin ─────────────────────────────────────────────────────────────────────

async def notify_admin(context: ContextTypes.DEFAULT_TYPE, text: str,
                       reply_markup=None):
    if not ADMIN_CHAT_ID:
        return
    try:
        await context.bot.send_message(
            chat_id=int(ADMIN_CHAT_ID), text=text, parse_mode="HTML",
            reply_markup=reply_markup,
        )
    except Exception:
        logger.warning("Could not notify admin")


# ── Master notification ───────────────────────────────────────────────────────

async def notify_masters(context: ContextTypes.DEFAULT_TYPE,
                         request_data: dict, customer_name: str) -> int:
    masters = db.find_masters(request_data["service"], request_data["location"])
    notified = 0
    for m in masters:
        lang = db.get_user_lang(m["user_id"])
        svc   = service_label(request_data["service"], lang)
        urgency = t(f"urgency_{request_data['urgency']}", lang)
        text  = t("notify_master_new_request", lang,
                  service=svc,
                  location=request_data["location"],
                  urgency=urgency,
                  description=request_data["description"],
                  customer_name=customer_name)
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton(t("btn_accept_job", lang),
                                 callback_data=f"accept_{request_data['id']}")
        ]])
        try:
            await context.bot.send_message(
                chat_id=m["user_id"], text=text, reply_markup=keyboard,
            )
            notified += 1
        except Exception:
            logger.warning("Could not notify master %s", m["user_id"])
    return notified


async def notify_pending_clients(context: ContextTypes.DEFAULT_TYPE,
                                 master: dict) -> int:
    """When a master registers, notify matching clients and alert the master."""
    open_reqs = db.get_open_requests_for_master(master)
    if not open_reqs:
        return 0

    notified = 0
    for req in open_reqs:
        client_lang = db.get_user_lang(req["customer_id"])
        svc = service_label(master["services"][0], client_lang) if master["services"] else "?"
        try:
            await context.bot.send_message(
                chat_id=req["customer_id"],
                text=t("notify_client_new_master", client_lang,
                        req_id=req["id"], service=svc, location=master["location"]),
                parse_mode="HTML",
            )
            notified += 1
        except Exception:
            logger.warning("Could not notify customer %s", req["customer_id"])

    master_lang = db.get_user_lang(master["user_id"])
    count = len(open_reqs)
    noun  = plural_jobs(count, master_lang)
    svc   = service_label(master["services"][0], master_lang) if master["services"] else "?"
    try:
        await context.bot.send_message(
            chat_id=master["user_id"],
            text=t("notify_master_waiting_jobs", master_lang,
                   count=count, noun=noun, service=svc),
            parse_mode="HTML",
        )
    except Exception:
        pass
    return notified


# ── /start → language picker ──────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🇷🇺 Русский",  callback_data="lang_ru"),
        InlineKeyboardButton("🇬🇧 English",  callback_data="lang_en"),
        InlineKeyboardButton("🇹🇯 Тоҷикӣ",  callback_data="lang_tj"),
    ]])
    await update.message.reply_text(
        t("choose_language"),
        reply_markup=kb,
    )


async def lang_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Store chosen language then always show the role picker.

    Returning users see a welcome-back greeting followed by the same
    role buttons as new users.  Choosing "I need a master" enters the
    customer flow; choosing "I am a master" enters (re-)registration.
    The reply keyboard with shortcuts is sent alongside so it's
    immediately available.
    """
    query = update.callback_query
    lang  = query.data.replace("lang_", "")
    context.user_data["lang"] = lang
    db.set_user_lang(query.from_user.id, lang)

    try:
        await query.answer()
    except Exception:
        pass

    user_id  = query.from_user.id
    master   = db.get_master(user_id)
    customer = db.get_customer(user_id)

    role_kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(t("btn_i_need_master", lang),
                              callback_data="role_customer")],
        [InlineKeyboardButton(t("btn_i_am_master", lang),
                              callback_data="role_master")],
    ])

    await query.edit_message_text(
        t("welcome", lang),
        reply_markup=role_kb,
        parse_mode="HTML",
    )

    # Re-attach the persistent reply keyboard for returning users
    if master:
        await context.bot.send_message(
            chat_id=user_id,
            text=t("welcome_back_master", lang, name=master["name"]),
            reply_markup=master_keyboard(lang),
            parse_mode="HTML",
        )
    elif customer:
        await context.bot.send_message(
            chat_id=user_id,
            text=t("welcome_back_customer", lang, name=customer["name"]),
            reply_markup=client_keyboard(lang),
            parse_mode="HTML",
        )


# ── Role selection (ConversationHandler entry point) ──────────────────────────

async def role_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)

    if query.data == "role_customer":
        await query.edit_message_text(
            t("ask_service", lang),
            reply_markup=build_service_keyboard(lang=lang, multi=False),
            parse_mode="HTML",
        )
        return C_SERVICE

    # role_master
    await query.edit_message_text(
        t("ask_master_name", lang),
        parse_mode="HTML",
    )
    return M_NAME


# ══════════════════════════════════════════════════
#               CUSTOMER CONVERSATION
# ══════════════════════════════════════════════════

async def customer_flow_entry(update: Update,
                              context: ContextTypes.DEFAULT_TYPE):
    """Entry triggered by the '🔍 Find a Master' reply-keyboard button."""
    lang = get_lang(context, update.effective_user.id)
    await update.message.reply_text(
        t("ask_service", lang),
        reply_markup=build_service_keyboard(lang=lang, multi=False),
        parse_mode="HTML",
    )
    return C_SERVICE


async def customer_service(update: Update,
                           context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)
    data = query.data

    if data == "svc_other":
        await query.edit_message_text(t("ask_service_other", lang))
        return C_SERVICE_OTHER

    service_key = data.replace("svc_", "")
    label = t(f"svc_{service_key}", lang)
    pricing = t("pricing_note", lang)
    await query.edit_message_text(
        t("ask_subservice", lang, label=label, pricing=pricing),
        reply_markup=build_subservice_keyboard(service_key, lang=lang),
        parse_mode="HTML",
    )
    context.user_data["service"] = service_key
    return C_SUBSERVICE


async def customer_subservice(update: Update,
                              context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)
    _, cat_key, idx_str = query.data.rsplit("_", 2)
    idx   = int(idx_str)
    name  = sub_name(cat_key, idx, lang)
    price = SERVICE_CATEGORIES[cat_key]["items"][idx][1]
    context.user_data["service"]        = cat_key
    context.user_data["service_detail"] = f"{name} ({price})"
    svc_lbl = t(f"svc_{cat_key}", lang)
    await query.edit_message_text(
        f"{svc_lbl}: <b>{name}</b>\n"
        f"💰 {price}\n\n"
        f"📍 <b>{t('ask_city', lang)}</b>",
        reply_markup=build_city_keyboard(lang),
        parse_mode="HTML",
    )
    return C_LOCATION


async def customer_subservice_back(update: Update,
                                   context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)
    await query.edit_message_text(
        t("ask_service", lang),
        reply_markup=build_service_keyboard(lang=lang, multi=False),
        parse_mode="HTML",
    )
    return C_SERVICE


async def customer_service_other(update: Update,
                                 context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    text = update.message.text.strip()
    context.user_data["service"]        = "other"
    context.user_data["service_detail"] = text
    await update.message.reply_text(
        t("service_other_recorded", lang, detail=text),
        reply_markup=build_city_keyboard(lang),
        parse_mode="HTML",
    )
    return C_LOCATION


async def customer_city_chosen(update: Update,
                               context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)
    city = normalize_city(query.data.replace("city_", ""))
    context.user_data["location"]    = city
    context.user_data["description"] = context.user_data.get("service_detail", "")
    await query.edit_message_text(
        t("city_and_urgency", lang, city=city),
        reply_markup=urgency_keyboard(lang),
        parse_mode="HTML",
    )
    return C_URGENCY


async def customer_location(update: Update,
                            context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    context.user_data["location"]    = normalize_city(update.message.text.strip())
    context.user_data["description"] = context.user_data.get("service_detail", "")
    await update.message.reply_text(
        t("ask_urgency", lang),
        reply_markup=urgency_keyboard(lang),
        parse_mode="HTML",
    )
    return C_URGENCY


async def customer_urgency(update: Update,
                           context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)
    context.user_data["urgency"] = query.data.replace("urg_", "")
    await query.edit_message_text(t("ask_name", lang), parse_mode="HTML")
    return C_NAME


async def customer_name(update: Update,
                        context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    name = update.message.text.strip()
    if not validate_name(name):
        await update.message.reply_text(t("invalid_name", lang))
        return C_NAME
    context.user_data["name"] = name
    await update.message.reply_text(t("ask_phone", lang), parse_mode="HTML")
    return C_PHONE


async def customer_phone(update: Update,
                         context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    phone = update.message.text.strip()
    if not validate_phone(phone):
        await update.message.reply_text(t("invalid_phone", lang))
        return C_PHONE
    context.user_data["phone"] = phone
    d = context.user_data
    svc = service_label(d["service"], lang)
    if d.get("service_detail"):
        svc += f" — {d['service_detail']}"
    urgency = t(f"urgency_{d['urgency']}", lang)
    summary = t("request_summary", lang,
                service=svc, location=d["location"],
                urgency=urgency, name=d["name"], phone=d["phone"])
    await update.message.reply_text(
        summary, reply_markup=confirm_keyboard("creq", lang), parse_mode="HTML",
    )
    return C_CONFIRM


async def customer_confirm(update: Update,
                           context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)

    if query.data == "creq_no":
        await query.edit_message_text(t("request_cancelled", lang))
        return ConversationHandler.END

    d    = context.user_data
    user = query.from_user

    db.upsert_customer(
        user_id=user.id, username=user.username or "",
        name=d["name"], location=d["location"], phone=d["phone"],
    )
    req_id = db.create_request(
        customer_id=user.id, service=d["service"],
        service_detail=d.get("service_detail", ""),
        location=d["location"], description=d["description"],
        urgency=d["urgency"], phone=d["phone"],
    )

    await query.edit_message_text(
        t("request_submitted", lang), parse_mode="HTML",
    )

    request_data = {
        "id": req_id, "service": d["service"],
        "location": d["location"], "description": d["description"],
        "urgency": d["urgency"],
    }
    notified = await notify_masters(context, request_data, d["name"])

    # Admin notification (always Russian)
    svc_admin = service_label(d["service"], "ru")
    if d.get("service_detail"):
        svc_admin += f" — {d['service_detail']}"
    urgency_admin = URGENCY_LEVELS.get(d["urgency"], d["urgency"])
    await notify_admin(context,
        t("admin_new_request", "ru",
          name=d["name"], phone=d["phone"], service=svc_admin,
          location=d["location"], description=d["description"],
          urgency=urgency_admin, notified=notified),
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("💬 Написать клиенту",
                                 url=_tg_url(user.id, user.username)),
        ]]),
    )

    # Show client the available masters
    available = db.find_masters(d["service"], d["location"])
    if available:
        lines = [t("available_masters_header", lang,
                   service=service_label(d["service"], lang))]
        buttons = []
        for m in available[:5]:
            lines.append(t("master_card", lang,
                           name=m["name"], rate=m["hourly_rate"],
                           rating=rating_str(m, lang), phone=m["phone"]))
            buttons.append([InlineKeyboardButton(
                t("btn_write_to", lang, name=m["name"]),
                url=_tg_url(m["user_id"], m["username"]),
            )])
        await context.bot.send_message(
            chat_id=user.id,
            text="\n\n".join(lines),
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    else:
        await context.bot.send_message(
            chat_id=user.id,
            text=t("no_masters_found", lang,
                   service=service_label(d["service"], lang),
                   location=d["location"]),
        )

    await context.bot.send_message(
        chat_id=user.id,
        text=t("use_buttons_below", lang),
        reply_markup=client_keyboard(lang),
    )
    for key in ("name", "phone", "service", "service_detail", "location",
                "description", "urgency"):
        context.user_data.pop(key, None)
    return ConversationHandler.END


# ══════════════════════════════════════════════════
#               MASTER CONVERSATION
# ══════════════════════════════════════════════════

async def master_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    name = update.message.text.strip()
    if not validate_name(name):
        await update.message.reply_text(t("invalid_name", lang))
        return M_NAME
    context.user_data["name"] = name
    await update.message.reply_text(
        t("master_greeting", lang, name=name),
        reply_markup=build_city_keyboard(lang),
        parse_mode="HTML",
    )
    return M_LOCATION


async def master_city_chosen(update: Update,
                             context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)
    city = normalize_city(query.data.replace("city_", ""))
    context.user_data["location"] = city
    await query.edit_message_text(
        t("city_and_ask_phone", lang, city=city), parse_mode="HTML",
    )
    return M_PHONE


async def master_location(update: Update,
                          context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    context.user_data["location"] = normalize_city(update.message.text.strip())
    await update.message.reply_text(t("ask_master_phone", lang), parse_mode="HTML")
    return M_PHONE


async def master_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    phone = update.message.text.strip()
    if not validate_phone(phone):
        await update.message.reply_text(t("invalid_phone", lang))
        return M_PHONE
    context.user_data["phone"] = phone
    pricing = t("pricing_note", lang)
    await update.message.reply_text(
        t("ask_master_services_multi", lang, pricing=pricing),
        reply_markup=build_service_keyboard(lang=lang, multi=True, show_other=False),
        parse_mode="HTML",
    )
    return M_SERVICES


async def master_category_chosen(update: Update,
                                 context: ContextTypes.DEFAULT_TYPE):
    """Toggle a service category in/out of the master's selection list."""
    query = update.callback_query
    await query.answer()
    lang    = get_lang(context, query.from_user.id)
    cat_key = query.data.replace("svc_", "")

    selected = context.user_data.get("services", [])
    if cat_key in selected:
        selected.remove(cat_key)
    else:
        selected.append(cat_key)
    context.user_data["services"] = selected

    pricing = t("pricing_note", lang)
    await query.edit_message_text(
        t("ask_master_services_multi", lang, pricing=pricing),
        reply_markup=build_service_keyboard(lang=lang, selected=selected,
                                            multi=True, show_other=False),
        parse_mode="HTML",
    )
    return M_SERVICES


async def master_services_done(update: Update,
                               context: ContextTypes.DEFAULT_TYPE):
    """User pressed 'Done' after selecting services."""
    query = update.callback_query
    await query.answer()
    lang     = get_lang(context, query.from_user.id)
    selected = context.user_data.get("services", [])

    if not selected:
        await query.answer(t("master_no_services_selected", lang),
                           show_alert=True)
        return M_SERVICES

    await query.edit_message_text(
        t("ask_master_rate", lang),
        parse_mode="HTML",
    )
    return M_HOURLY_RATE


async def master_hourly_rate(update: Update,
                             context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    text = update.message.text.strip().replace(",", "").replace(" ", "")
    try:
        rate = float(text)
        if rate <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(t("invalid_rate", lang))
        return M_HOURLY_RATE
    context.user_data["hourly_rate"] = rate
    await update.message.reply_text(t("ask_master_experience", lang),
                                    parse_mode="HTML")
    return M_EXPERIENCE


async def master_experience(update: Update,
                            context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    try:
        exp = int(update.message.text.strip())
        if exp < 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(t("invalid_experience", lang))
        return M_EXPERIENCE
    context.user_data["experience"] = exp
    await update.message.reply_text(t("ask_master_description", lang),
                                    parse_mode="HTML")
    return M_DESCRIPTION


async def master_description(update: Update,
                             context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    context.user_data["description"] = update.message.text.strip()
    d = context.user_data
    svc_str = ", ".join(service_label(s, lang) for s in d["services"]) if d["services"] else "—"
    summary = t("master_profile_summary_multi", lang,
                name=d["name"], location=d["location"], phone=d["phone"],
                services=svc_str, rate=d["hourly_rate"],
                experience=d["experience"], description=d["description"])
    await update.message.reply_text(
        summary, reply_markup=confirm_keyboard("mreg", lang), parse_mode="HTML",
    )
    return M_CONFIRM


async def master_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_lang(context, query.from_user.id)

    if query.data == "mreg_no":
        await query.edit_message_text(t("registration_cancelled", lang))
        return ConversationHandler.END

    d    = context.user_data
    user = query.from_user

    db.upsert_master(
        user_id=user.id, username=user.username or "",
        name=d["name"], location=d["location"], phone=d["phone"],
        services=d["services"], hourly_rate=d["hourly_rate"],
        experience=d["experience"], description=d["description"],
    )

    await query.edit_message_text(
        t("master_registered", lang, name=d["name"], location=d["location"]),
        parse_mode="HTML",
    )
    await context.bot.send_message(
        chat_id=user.id,
        text=t("use_buttons_below", lang),
        reply_markup=master_keyboard(lang),
    )

    master_data = db.get_master(user.id)
    if master_data:
        await notify_pending_clients(context, master_data)

    svc_admin = ", ".join(service_label(s, "ru") for s in d["services"]) if d["services"] else "—"
    await notify_admin(context,
        t("admin_new_master", "ru",
          name=d["name"], location=d["location"], phone=d["phone"],
          service=svc_admin, rate=d["hourly_rate"], experience=d["experience"]),
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("💬 Написать мастеру",
                                 url=_tg_url(user.id, user.username)),
        ]]),
    )
    for key in ("name", "phone", "services", "location", "hourly_rate",
                "experience", "description"):
        context.user_data.pop(key, None)
    return ConversationHandler.END


# ══════════════════════════════════════════════════
#           STANDALONE CALLBACKS
# ══════════════════════════════════════════════════

async def accept_job(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query      = update.callback_query
    request_id = int(query.data.replace("accept_", ""))
    master     = db.get_master(query.from_user.id)

    if not master:
        master_lang = db.get_user_lang(query.from_user.id)
        await query.answer(t("err_not_master_accept", master_lang),
                           show_alert=True)
        return

    req = db.get_request(request_id)
    if not req:
        await query.answer("Request not found.", show_alert=True)
        return

    master_lang = db.get_user_lang(master["user_id"])

    if req["status"] != "open":
        await query.answer(t("err_already_taken", master_lang),
                           show_alert=True)
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass
        return

    success = db.accept_request(request_id, master["user_id"])
    if not success:
        await query.answer(t("err_accept_failed", master_lang),
                           show_alert=True)
        return

    try:
        await query.answer(t("accept_toast", master_lang))
    except Exception as e:
        logger.warning("query.answer failed in accept_job: %s", e)

    customer      = db.get_customer(req["customer_id"])
    customer_url  = _tg_url(req["customer_id"],
                             customer["username"] if customer else None)
    customer_name = customer["name"] if customer else "Customer"

    # Update master's message (phone hidden until customer approves — §1.7)
    try:
        await query.edit_message_text(
            t("master_accepted_message", master_lang,
              customer_name=customer_name),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton(t("btn_write_to_client", master_lang),
                                     url=customer_url),
            ]]),
        )
    except Exception as e:
        logger.error("Could not edit master acceptance message: %s", e)

    # Notify customer in their language
    customer_lang = db.get_user_lang(req["customer_id"])
    svc           = service_label(req["service"], customer_lang)
    master_url    = _tg_url(master["user_id"], master["username"])
    keyboard      = InlineKeyboardMarkup([
        [InlineKeyboardButton(t("btn_write_to_master", customer_lang),
                              url=master_url)],
        [InlineKeyboardButton(t("btn_approve_master", customer_lang),
                              callback_data=f"approve_{request_id}"),
         InlineKeyboardButton(t("btn_reject_master", customer_lang),
                              callback_data=f"reject_{request_id}")],
    ])
    try:
        await context.bot.send_message(
            chat_id=req["customer_id"],
            text=t("notify_client_master_responded", customer_lang,
                   master_name=master["name"], service=svc,
                   rating=master["rating"], rating_count=master["rating_count"],
                   rate=master["hourly_rate"], phone=master["phone"]),
            reply_markup=keyboard,
        )
    except Exception as e:
        logger.error("Could not notify customer %s: %s", req["customer_id"], e,
                     exc_info=True)

    await notify_admin(context,
        t("admin_master_accepted", "ru",
          master_name=master["name"], master_phone=master["phone"],
          customer_name=customer_name, customer_phone=req["phone"],
          service=service_label(req["service"], "ru"),
          location=req["location"]),
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("💬 Написать мастеру",
                                 url=_tg_url(master["user_id"], master["username"])),
            InlineKeyboardButton("💬 Написать клиенту", url=customer_url),
        ]]),
    )


async def customer_approve_master(update: Update,
                                  context: ContextTypes.DEFAULT_TYPE):
    query      = update.callback_query
    await query.answer()
    request_id = int(query.data.replace("approve_", ""))
    req        = db.get_request(request_id)
    lang       = get_lang(context, query.from_user.id)

    if not req or req["status"] != "accepted":
        await query.edit_message_text(t("request_not_relevant", lang))
        return

    master = db.get_master(req["assigned_master"])
    if not master:
        await query.edit_message_text(t("master_data_not_found", lang))
        return

    master_url = _tg_url(master["user_id"], master["username"])
    await query.edit_message_text(
        t("client_approved_master", lang,
          master_name=master["name"], phone=master["phone"]),
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton(t("btn_write_to_master", lang), url=master_url),
        ]]),
        parse_mode="HTML",
    )

    customer      = db.get_customer(req["customer_id"])
    customer_url  = _tg_url(req["customer_id"],
                             customer["username"] if customer else None)
    customer_name = customer["name"] if customer else "Customer"
    master_lang   = db.get_user_lang(master["user_id"])
    try:
        await context.bot.send_message(
            chat_id=master["user_id"],
            text=t("notify_master_approved", master_lang,
                   customer_name=customer_name,
                   req_id=request_id, phone=req["phone"]),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton(t("btn_write_to_client", master_lang),
                                     url=customer_url),
            ]]),
        )
    except Exception as e:
        logger.error("Could not notify master %s: %s", master["user_id"], e,
                     exc_info=True)


async def customer_reject_master(update: Update,
                                 context: ContextTypes.DEFAULT_TYPE):
    query      = update.callback_query
    await query.answer()
    request_id = int(query.data.replace("reject_", ""))
    req        = db.get_request(request_id)
    lang       = get_lang(context, query.from_user.id)

    if not req or req["status"] != "accepted":
        await query.edit_message_text(t("request_not_relevant", lang))
        return

    old_master = db.get_master(req["assigned_master"])
    db.reject_master(request_id)

    await query.edit_message_text(
        t("client_rejected_master", lang), parse_mode="HTML",
    )

    if old_master:
        master_lang = db.get_user_lang(old_master["user_id"])
        try:
            await context.bot.send_message(
                chat_id=old_master["user_id"],
                text=t("notify_master_rejected", master_lang, req_id=request_id),
            )
        except Exception as e:
            logger.error("Could not notify master %s: %s",
                         old_master["user_id"], e, exc_info=True)

    # Re-notify other masters about the reopened request (§1.8)
    refreshed_req = db.get_request(request_id)
    if refreshed_req and refreshed_req["status"] == "open":
        customer = db.get_customer(req["customer_id"])
        cname = customer["name"] if customer else "Customer"
        request_data = {
            "id": request_id,
            "service": refreshed_req["service"],
            "location": refreshed_req["location"],
            "description": refreshed_req["description"],
            "urgency": refreshed_req["urgency"],
        }
        await notify_masters(context, request_data, cname)

    admin_markup = None
    if old_master:
        admin_markup = InlineKeyboardMarkup([[
            InlineKeyboardButton("💬 Написать мастеру",
                                 url=_tg_url(old_master["user_id"],
                                             old_master["username"])),
        ]])
    await notify_admin(context,
        t("admin_client_rejected", "ru",
          req_id=request_id,
          master_name=old_master["name"] if old_master else "?"),
        reply_markup=admin_markup,
    )


# ══════════════════════════════════════════════════
#           COMMAND HANDLERS
# ══════════════════════════════════════════════════

async def my_jobs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang    = get_lang(context, user_id)
    master  = db.get_master(user_id)

    if not master:
        customer = db.get_customer(user_id)
        msg = t("not_a_master", lang) if customer else t("not_registered", lang)
        await update.message.reply_text(msg)
        return

    jobs = db.get_open_requests_for_master(master)
    if not jobs:
        await update.message.reply_text(t("no_open_jobs", lang))
        return

    for job in jobs[:5]:
        svc     = service_label(job["service"], lang)
        urgency = t(f"urgency_{job['urgency']}", lang)
        await update.message.reply_text(
            t("job_card", lang, req_id=job["id"], service=svc,
              location=job["location"], urgency=urgency,
              description=job["description"]),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton(t("btn_accept", lang),
                                     callback_data=f"accept_{job['id']}")
            ]]),
            parse_mode="HTML",
        )


async def my_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id  = update.effective_user.id
    lang     = get_lang(context, user_id)
    requests = db.get_customer_requests(user_id)

    if not requests:
        await update.message.reply_text(t("no_requests", lang))
        return

    status_map = {
        "open":      t("status_open",      lang),
        "accepted":  t("status_accepted",  lang),
        "completed": t("status_completed", lang),
        "cancelled": t("status_cancelled", lang),
    }
    for r in requests:
        svc    = service_label(r["service"], lang)
        status = status_map.get(r["status"], r["status"])
        text   = t("request_card", lang, req_id=r["id"], service=svc,
                   status=status, location=r["location"],
                   description=r["description"])
        if r["assigned_master"] and r["master_name"]:
            m_link = _tg_link(r["master_user_id"], r.get("master_username"),
                               r["master_name"])
            text  += t("request_card_master", lang,
                        master_link=m_link, rating=r["master_rating"],
                        phone=r["master_phone"])
        buttons = []
        if r["status"] == "open":
            buttons.append([InlineKeyboardButton(
                t("btn_cancel_request", lang),
                callback_data=f"cancelreq_{r['id']}",
            )])
        if r["status"] == "accepted":
            if r["assigned_master"]:
                buttons.append([
                    InlineKeyboardButton(t("btn_approve_master", lang),
                                         callback_data=f"approve_{r['id']}"),
                    InlineKeyboardButton(t("btn_reject_master", lang),
                                         callback_data=f"reject_{r['id']}"),
                ])
            buttons.append([InlineKeyboardButton(
                t("btn_mark_complete", lang),
                callback_data=f"complete_{r['id']}",
            )])
        if r["status"] == "completed" and not db.has_review(r["id"]):
            buttons.append([InlineKeyboardButton(
                t("btn_leave_review", lang),
                callback_data=f"review_{r['id']}",
            )])
        markup = InlineKeyboardMarkup(buttons) if buttons else None
        await update.message.reply_text(text, reply_markup=markup, parse_mode="HTML")


async def complete_job_callback(update: Update,
                                context: ContextTypes.DEFAULT_TYPE):
    query      = update.callback_query
    await query.answer()
    lang       = get_lang(context, query.from_user.id)
    request_id = int(query.data.replace("complete_", ""))
    if db.complete_request(request_id):
        await query.edit_message_text(t("job_completed", lang), parse_mode="HTML")
    else:
        await query.edit_message_text(t("job_complete_error", lang))


async def cancel_request_callback(update: Update,
                                  context: ContextTypes.DEFAULT_TYPE):
    """Customer cancels an open request (§1.3)."""
    query      = update.callback_query
    await query.answer()
    lang       = get_lang(context, query.from_user.id)
    request_id = int(query.data.replace("cancelreq_", ""))
    if db.cancel_request(request_id, query.from_user.id):
        await query.edit_message_text(
            t("request_cancelled_by_user", lang, req_id=request_id))
    else:
        await query.edit_message_text(t("request_cancel_error", lang))


# ── Review conversation ────────────────────────────────────────────────────────

async def review_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query      = update.callback_query
    await query.answer()
    lang       = get_lang(context, query.from_user.id)
    request_id = int(query.data.replace("review_", ""))
    context.user_data["review_request_id"] = request_id
    buttons = [
        [InlineKeyboardButton(f"{'⭐' * i}", callback_data=f"rate_{i}")]
        for i in range(1, 6)
    ]
    await query.edit_message_text(
        t("ask_rating", lang),
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="HTML",
    )
    return R_RATING


async def review_rating(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query  = update.callback_query
    await query.answer()
    lang   = get_lang(context, query.from_user.id)
    rating = int(query.data.replace("rate_", ""))
    context.user_data["review_rating"] = rating
    await query.edit_message_text(
        t("rating_given", lang, stars="⭐" * rating),
        parse_mode="HTML",
    )
    return R_COMMENT


async def review_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang    = get_lang(context, update.effective_user.id)
    comment = update.message.text.strip()
    skip_words: list = STRINGS.get(lang, STRINGS["ru"]).get("skip_words", [])
    if comment.lower() in [w.lower() for w in skip_words]:
        comment = ""

    request_id = context.user_data["review_request_id"]
    rating     = context.user_data["review_rating"]
    req        = db.get_request(request_id)

    if req and req["assigned_master"]:
        db.create_review(
            request_id=request_id,
            customer_id=update.effective_user.id,
            master_id=req["assigned_master"],
            rating=rating, comment=comment,
        )
        await update.message.reply_text(t("review_saved", lang), parse_mode="HTML")
    else:
        await update.message.reply_text(t("review_error", lang))

    context.user_data.pop("review_request_id", None)
    context.user_data.pop("review_rating", None)
    return ConversationHandler.END


# ── Other commands ─────────────────────────────────────────────────────────────

async def availability_toggle(update: Update,
                              context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang    = get_lang(context, user_id)
    result  = db.toggle_availability(user_id)
    if result is None:
        customer = db.get_customer(user_id)
        msg = (t("not_a_master_avail", lang)
               if customer else t("not_registered_avail", lang))
        await update.message.reply_text(msg)
        return
    status = t("status_available", lang) if result else t("status_unavailable", lang)
    await update.message.reply_text(
        t("availability_updated", lang, status=status), parse_mode="HTML",
    )


async def my_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang    = get_lang(context, user_id)
    master  = db.get_master(user_id)
    if master:
        services_str = ", ".join(service_label(s, lang) for s in master["services"])
        status = (t("status_available", lang)
                  if master["available"] else t("status_unavailable", lang))
        await update.message.reply_text(
            t("master_profile", lang,
              name=master["name"], location=master["location"],
              phone=master["phone"], services=services_str,
              rate=master["hourly_rate"], experience=master["experience"],
              rating=master["rating"], rating_count=master["rating_count"],
              status=status),
            parse_mode="HTML",
        )
        return

    customer = db.get_customer(user_id)
    if customer:
        await update.message.reply_text(
            t("client_profile", lang,
              name=customer["name"], location=customer["location"],
              phone=customer["phone"]),
            parse_mode="HTML",
        )
        return

    await update.message.reply_text(t("not_registered_profile", lang))


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    await update.message.reply_text(t("help_text", lang), parse_mode="HTML")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_lang(context, update.effective_user.id)
    for key in ("name", "phone", "service", "service_detail", "location",
                "description", "urgency", "services", "hourly_rate",
                "experience", "review_request_id", "review_rating"):
        context.user_data.pop(key, None)
    await update.message.reply_text(
        t("operation_cancelled", lang),
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END


# ── Conversation fallback (§1.4) ──────────────────────────────────────────────

async def conversation_fallback(update: Update,
                                context: ContextTypes.DEFAULT_TYPE):
    """Catch-all for unexpected input during a conversation."""
    lang = get_lang(context, update.effective_user.id)
    await update.message.reply_text(t("conversation_fallback", lang))


async def conversation_timeout_handler(update: Update,
                                       context: ContextTypes.DEFAULT_TYPE):
    """Called when a conversation times out (30 min idle)."""
    if update and update.effective_user:
        lang = get_lang(context, update.effective_user.id)
        try:
            await context.bot.send_message(
                chat_id=update.effective_user.id,
                text=t("conversation_timeout", lang),
            )
        except Exception:
            pass
    return ConversationHandler.END


# ── Bot command menu ───────────────────────────────────────────────────────────

async def post_init(application):
    await application.bot.set_my_commands([
        BotCommand("start",        "Start / create a new request · Начать · Оғоз"),
        BotCommand("profile",      "Your profile · Профиль · Профил"),
        BotCommand("myrequests",   "My requests (customers) · Мои заявки"),
        BotCommand("myjobs",       "Open orders (masters) · Мои заказы"),
        BotCommand("availability", "Toggle availability (masters) · Статус"),
        BotCommand("help",         "Help · Помощь · Кӯмак"),
        BotCommand("cancel",       "Cancel current operation · Отмена"),
    ])


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    if not BOT_TOKEN:
        print("ERROR: Set BOT_TOKEN in your .env file.")
        return

    db.init_db()

    persistence = PicklePersistence(filepath="bot_persistence.pickle")
    app = (ApplicationBuilder()
           .token(BOT_TOKEN)
           .persistence(persistence)
           .post_init(post_init)
           .build())

    conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(role_chosen, pattern="^role_"),
            MessageHandler(filters.Text(_ALL_FIND_MASTER), customer_flow_entry),
        ],
        states={
            C_SERVICE: [
                CallbackQueryHandler(customer_service, pattern="^svc_"),
            ],
            C_SERVICE_OTHER: [
                MessageHandler(filters.TEXT & ~filters.COMMAND,
                               customer_service_other),
            ],
            C_SUBSERVICE: [
                CallbackQueryHandler(customer_subservice,
                                     pattern=r"^sub_[^_]+_\d+$"),
                CallbackQueryHandler(customer_subservice_back,
                                     pattern="^sub_back$"),
                CallbackQueryHandler(customer_service,
                                     pattern="^svc_other$"),
            ],
            C_LOCATION: [
                CallbackQueryHandler(customer_city_chosen, pattern="^city_"),
                MessageHandler(filters.TEXT & ~filters.COMMAND,
                               customer_location),
            ],
            C_URGENCY: [
                CallbackQueryHandler(customer_urgency, pattern="^urg_"),
            ],
            C_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, customer_name),
            ],
            C_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, customer_phone),
            ],
            C_CONFIRM: [
                CallbackQueryHandler(customer_confirm, pattern="^creq_"),
            ],
            M_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, master_name),
            ],
            M_LOCATION: [
                CallbackQueryHandler(master_city_chosen, pattern="^city_"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, master_location),
            ],
            M_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, master_phone),
            ],
            M_SERVICES: [
                CallbackQueryHandler(master_category_chosen, pattern="^svc_"),
                CallbackQueryHandler(master_services_done, pattern="^svc_done$"),
            ],
            M_HOURLY_RATE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, master_hourly_rate),
            ],
            M_EXPERIENCE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, master_experience),
            ],
            M_DESCRIPTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, master_description),
            ],
            M_CONFIRM: [
                CallbackQueryHandler(master_confirm, pattern="^mreg_"),
            ],
            ConversationHandler.TIMEOUT: [
                MessageHandler(filters.ALL, conversation_timeout_handler),
                CallbackQueryHandler(conversation_timeout_handler),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(filters.ALL, conversation_fallback),
        ],
        allow_reentry=True,
        conversation_timeout=1800,
        per_message=False,
        name="main_conv",
        persistent=True,
    )

    review_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(review_start, pattern="^review_"),
        ],
        states={
            R_RATING: [
                CallbackQueryHandler(review_rating, pattern="^rate_"),
            ],
            R_COMMENT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, review_comment),
            ],
            ConversationHandler.TIMEOUT: [
                MessageHandler(filters.ALL, conversation_timeout_handler),
                CallbackQueryHandler(conversation_timeout_handler),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(filters.ALL, conversation_fallback),
        ],
        allow_reentry=True,
        conversation_timeout=1800,
        per_message=False,
        name="review_conv",
        persistent=True,
    )

    # Registration order matters: top-level handlers before conv handlers.
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(lang_chosen, pattern="^lang_"))
    app.add_handler(CommandHandler("help",         help_cmd))
    app.add_handler(CommandHandler("profile",      my_profile))
    app.add_handler(CommandHandler("myrequests",   my_requests))
    app.add_handler(CommandHandler("myjobs",       my_jobs))
    app.add_handler(CommandHandler("availability", availability_toggle))
    # Reply keyboard buttons — all language variants
    app.add_handler(MessageHandler(filters.Text(_ALL_MY_REQUESTS),   my_requests))
    app.add_handler(MessageHandler(filters.Text(_ALL_MY_JOBS),       my_jobs))
    app.add_handler(MessageHandler(filters.Text(_ALL_PROFILE),       my_profile))
    app.add_handler(MessageHandler(filters.Text(_ALL_HELP),          help_cmd))
    app.add_handler(MessageHandler(filters.Text(_ALL_TOGGLE_STATUS), availability_toggle))
    app.add_handler(conv)
    app.add_handler(review_conv)
    app.add_handler(CallbackQueryHandler(accept_job,              pattern="^accept_"))
    app.add_handler(CallbackQueryHandler(customer_approve_master, pattern="^approve_"))
    app.add_handler(CallbackQueryHandler(customer_reject_master,  pattern="^reject_"))
    app.add_handler(CallbackQueryHandler(complete_job_callback,   pattern="^complete_"))
    app.add_handler(CallbackQueryHandler(cancel_request_callback, pattern="^cancelreq_"))

    print("UstoGo is running...")
    app.run_polling()


if __name__ == "__main__":
    main()

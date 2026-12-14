import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
from threading import Thread
from datetime import datetime, timedelta

TOKEN = "9129410193:AAG_58zvatQlJWowqrfy4lCGZILQ8b93-Ok"
FONDATORE_ID = 8555295746
FONDATORE_USERNAME = "@RexonResell"

bot = telebot.TeleBot(TOKEN)
boosts = {} # id -> {"qty":, "scadenza": datetime}
pending_shops = {}
approved_shops = {}
prodotti_vinted = []

# ============ PREZZI BOOST ============
PREZZI_BOOST = """
⚡ *PREZZI BOOST* ⚡
━━━━━━━━━━━━━━
🕐 *1 ORA* — 1€
📅 *1 GIORNO* — 3€
📅 *7 GIORNI* — 12€
📅 *30 GIORNI* — 30€
📅 *3 MESI* — 70€
👑 *PERMANENTE* — 120€

💳 Pagamento: contatta @RexonResell
⚡ Attivazione solo dal Fondatore
"""

app_web = Flask(__name__)
@app_web.route('/')
def home():
    return "Shop Club Ita Bot is ONLINE - @RexonResell"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app_web.run(host="0.0.0.0", port=port)
def keep_alive():
    t = Thread(target=run_web)
    t.start()

def is_fondatore(uid):
    return uid == FONDATORE_ID

def menu_principale():
    m = InlineKeyboardMarkup()
    m.row(InlineKeyboardButton("🏪 SHOP", callback_data="all_shop"), InlineKeyboardButton("👕 VETRINA", callback_data="vetrina_vinted"))
    m.row(InlineKeyboardButton("✨ VETRINA COMPLETA", callback_data="vetrina_completa"))
    m.row(InlineKeyboardButton("🏪 + SHOP", callback_data="crea_shop"), InlineKeyboardButton("👕 + PRODOTTO", callback_data="addprodotto"))
    m.row(InlineKeyboardButton("⚡ BOOST 💰", callback_data="boost"), InlineKeyboardButton("📢 ANNUNCI", callback_data="annunci"))
    m.row(InlineKeyboardButton("👑 @RexonResell", url="https://t.me/RexonResell"))
    return m

# ============ START ============
@bot.message_handler(commands=['start'])
def start(message):
    u = message.from_user
    b = boosts.get(u.id)
    boost_txt = "0 ⚡"
    if b:
        boost_txt = f"{b['qty']} ⚡ fino al {b['scadenza'].strftime('%d/%m %H:%M')}"
    testo = (
        f"✨ *SHOP CLUB ITA* 🇮🇹\n"
        f"━━━━━━━━━━━━━━\n\n"
        f"👋 Ciao *{u.first_name}*\n\n"
        f"🏪 Shop • 👕 Vinted • ⚡ Boost\n\n"
        f"🆔 `{u.id}`\n"
        f"⚡ Boost: *{boost_txt}*\n"
        f"👑 {FONDATORE_USERNAME}\n\n"
        f"👇 *Menu*"
    )
    bot.send_message(message.chat.id, testo, parse_mode="Markdown", reply_markup=menu_principale())

@bot.message_handler(commands=['help'])
def help_cmd(message):
    testo = (
        "✨ *SHOP CLUB ITA*\n"
        "━━━━━━━━━━━━━━\n\n"
        "🏪 /mioshop - Crea shop\n"
        "🏪 /shops - Tutti gli shop\n"
        "👕 /aggiungiprodotto - + Prodotto Vinted\n"
        "👕 /vetrina - Vetrina Vinted\n"
        "✨ /vetrinacompleta - Tutto insieme\n"
        "🔍 /cerca <nome>\n\n"
        "⚡ *BOOST*\n"
        "/boost <id> <tempo> - Solo @RexonResell\n"
        "Es: /boost 123456 7g\n"
        "Es: /boost 123456 1m\n"
        "Es: /boost 123456 24h\n"
        "/prezzi - Prezzi Boost\n"
        "/myboost - I tuoi boost\n\n"
        "📢 /annuncio - Solo @RexonResell\n"
        "👑 /approva <id> - /rifiuta <id>\n"
        "📩 /supporto"
    )
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ SHOP ============
@bot.message_handler(commands=['mioshop'])
def mioshop(message):
    uid = message.from_user.id
    if uid in approved_shops:
        bot.send_message(message.chat.id, f"✅ Shop *{approved_shops[uid]['nome']}* già approvato!\nVedi in /shops", parse_mode="Markdown")
        return
    if uid in pending_shops:
        bot.send_message(message.chat.id, f"⏳ In attesa...\n🏪 {pending_shops[uid]['nome']}", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, "🏪 *CREA SHOP* ✨\n\nNome del tuo shop?", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_nome_shop)

def step_nome_shop(message):
    uid = message.from_user.id
    pending_shops[uid] = {"nome": message.text, "username": message.from_user.username or "no-username", "foto": None, "prodotti": ""}
    bot.send_message(message.chat.id, f"🏪 *{message.text}*\n\n📸 Manda foto logo / shop o scrivi *salta*", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_foto_shop)

def step_foto_shop(message):
    uid = message.from_user.id
    if message.photo:
        pending_shops[uid]["foto"] = message.photo[-1].file_id
    elif not (message.text and message.text.lower() == "salta"):
        bot.send_message(message.chat.id, "Manda foto o scrivi *salta*")
        bot.register_next_step_handler(message, step_foto_shop)
        return
    bot.send_message(message.chat.id, "📦 Cosa vendi?\n*Es:* Nike Dunk, Stussy, Carhartt", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prodotti_shop)

def step_prodotti_shop(message):
    uid = message.from_user.id
    pending_shops[uid]["prodotti"] = message.text
    s = pending_shops[uid]
    bot.send_message(message.chat.id, f"✅ *Inviato!*\n\n🏪 *{s['nome']}*\n📦 {s['prodotti']}\n\n⏳ In attesa di {FONDATORE_USERNAME}", parse_mode="Markdown")
    bot.send_message(FONDATORE_ID, f"🔔 *NUOVO SHOP*\n\n🏪 *{s['nome']}*\n👤 @{s['username']} ID `{uid}`\n📦 {s['prodotti']}\n\n✅ /approva {uid}\n❌ /rifiuta {uid}", parse_mode="Markdown")
    if s["foto"]:
        bot.send_photo(FONDATORE_ID, s["foto"], caption=f"Foto {s['nome']}")

@bot.message_handler(commands=['stato'])
def stato(message):
    uid = message.from_user.id
    if uid in approved_shops:
        bot.send_message(message.chat.id, "✅ Approvato!")
    elif uid in pending_shops:
        bot.send_message(message.chat.id, "⏳ In attesa...")
    else:
        bot.send_message(message.chat.id, "Nessuno shop. Fai /mioshop")

@bot.message_handler(commands=['approva'])
def approva(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, "⛔ Solo @RexonResell")
        return
    parts = message.text.split()
    target = int(parts[1])
    if target not in pending_shops:
        bot.send_message(message.chat.id, "Nessuno in attesa.")
        return
    s = pending_shops.pop(target)
    approved_shops[target] = s
    bot.send_message(message.chat.id, f"✅ *{s['nome']}* approvato!", parse_mode="Markdown")
    bot.send_message(target, f"🎉 *APPROVATO!* 🎉\n\n🏪 *{s['nome']}* ora è in vetrina!\nUsa /shops", parse_mode="Markdown")

@bot.message_handler(commands=['rifiuta'])
def rifiuta(message):
    if not is_fondatore(message.from_user.id):
        return
    target = int(message.text.split()[1])
    if target in pending_shops:
        s = pending_shops.pop(target)
        bot.send_message(message.chat.id, f"❌ {s['nome']} rifiutato.")
        bot.send_message(target, f"❌ Shop *{s['nome']}* non approvato.\nContatta {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['pending'])
def pending(message):
    if not is_fondatore(message.from_user.id):
        return
    if not pending_shops:
        bot.send_message(message.chat.id, "Nessuno in attesa.")
        return
    testo = "⏳ *IN ATTESA*\n\n"
    for uid, s in pending_shops.items():
        testo += f"🏪 {s['nome']} - @{s['username']} - `{uid}`\n"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ VETRINA CORTA ============
@bot.message_handler(commands=['shops'])
def shops(message):
    if not approved_shops:
        bot.send_message(message.chat.id, "🏪 *Nessuno shop*\nFai /mioshop per essere il primo!", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"🏪 *SHOP ({len(approved_shops)})* ✨\n━━━━━━━━━━━━━━", parse_mode="Markdown")
    for uid, s in approved_shops.items():
        testo = f"🏪 *{s['nome']}*\n👤 @{s['username']} | 📦 {s['prodotti']}"
        if s.get("foto"):
            bot.send_photo(message.chat.id, s["foto"], caption=testo, parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, testo, parse_mode="Markdown")

@bot.message_handler(commands=['aggiungiprodotto'])
def add_prodotto_start(message):
    bot.send_message(message.chat.id, "👕 *+ PRODOTTO VINTED*\n\nNome prodotto?", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_nome)

def step_prod_nome(message):
    bot.send_message(message.chat.id, "📏 Taglia? *Es:* 42 / M / L", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_taglia, message.text)

def step_prod_taglia(message, nome):
    bot.send_message(message.chat.id, "💰 Prezzo? *Es:* 89€", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_prezzo, nome, message.text)

def step_prod_prezzo(message, nome, taglia):
    bot.send_message(message.chat.id, "🔗 Link Vinted?", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_link, nome, taglia, message.text)

def step_prod_link(message, nome, taglia, prezzo):
    bot.send_message(message.chat.id, "📸 Foto o scrivi *salta*", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_foto, nome, taglia, prezzo, message.text)

def step_prod_foto(message, nome, taglia, prezzo, link):
    foto = message.photo[-1].file_id if message.photo else None
    prod = {"nome": nome, "taglia": taglia, "prezzo": prezzo, "link": link, "foto": foto, "user": f"@{message.from_user.username or message.from_user.first_name}"}
    prodotti_vinted.append(prod)
    bot.send_message(message.chat.id, f"✅ *Aggiunto!*\n\n👕 *{nome}* | 📏 {taglia} | 💰 {prezzo}\n🔗 {link}\n👤 {prod['user']}", parse_mode="Markdown")
    if foto:
        bot.send_photo(message.chat.id, foto, caption=f"👕 {nome} - {taglia} - {prezzo}")

@bot.message_handler(commands=['vetrina', 'prodotti'])
def vetrina_vinted(message):
    if not prodotti_vinted:
        bot.send_message(message.chat.id, "👕 *Vetrina vuota*\nFai /aggiungiprodotto", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"👕 *VETRINA VINTED ({len(prodotti_vinted)})* ✨\n━━━━━━━━━━━━━━", parse_mode="Markdown")
    for p in prodotti_vinted[-15:]:
        testo = f"👕 *{p['nome']}* | 📏 {p['taglia']} | 💰 {p['prezzo']}\n👤 {p['user']} | 🔗 {p['link']}"
        if p.get("foto"):
            bot.send_photo(message.chat.id, p["foto"], caption=testo, parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, testo, parse_mode="Markdown")

@bot.message_handler(commands=['vetrinacompleta'])
def vetrina_completa(message):
    bot.send_message(message.chat.id, "✨ *VETRINA COMPLETA* ✨\n━━━━━━━━━━━━━━", parse_mode="Markdown")
    if approved_shops:
        bot.send_message(message.chat.id, f"🏪 *SHOP ({len(approved_shops)})*", parse_mode="Markdown")
        for uid, s in approved_shops.items():
            testo = f"🏪 *{s['nome']}* | 👤 @{s['username']} | 📦 {s['prodotti']}"
            if s.get("foto"):
                bot.send_photo(message.chat.id, s["foto"], caption=testo, parse_mode="Markdown")
            else:
                bot.send_message(message.chat.id, testo, parse_mode="Markdown")
    if prodotti_vinted:
        bot.send_message(message.chat.id, f"👕 *VINTED ({len(prodotti_vinted)})*", parse_mode="Markdown")
        for p in prodotti_vinted[-15:]:
            testo = f"👕 *{p['nome']}* | 📏 {p['taglia']} | 💰 {p['prezzo']} | 🔗 {p['link']}"
            if p.get("foto"):
                bot.send_photo(message.chat.id, p["foto"], caption=testo, parse_mode="Markdown")
            else:
                bot.send_message(message.chat.id, testo, parse_mode="Markdown")
    bot.send_message(message.chat.id, f"✨ Fine!\n🏪 /mioshop | 👕 /aggiungiprodotto | ⚡ /prezzi", parse_mode="Markdown")

@bot.message_handler(commands=['cerca'])
def cerca(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Scrivi: /cerca nike")
        return
    q = parts[1].lower()
    trovati = [p for p in prodotti_vinted if q in p['nome'].lower()]
    if not trovati:
        bot.send_message(message.chat.id, f"🔎 Nessun risultato per *{q}*", parse_mode="Markdown")
        return
    for p in trovati:
        bot.send_message(message.chat.id, f"👕 *{p['nome']}* | 📏 {p['taglia']} | 💰 {p['prezzo']}\n🔗 {p['link']}", parse_mode="Markdown")

@bot.message_handler(commands=['shop'])
def shop(message):
    bot.send_message(message.chat.id, f"🛍️ *SHOP CLUB ITA*\n\n🏪 /shops - Tutti gli shop\n👕 /vetrina - Vetrina Vinted\n✨ /vetrinacompleta - Tutto\n⚡ /prezzi - Prezzi Boost\n\n👑 {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['drop'])
def drop(message):
    bot.send_message(message.chat.id, f"🔥 *DROP*\n\n• Jordan 4 - €140\n• AF1 - €70\n• Levi's 501 - €45\n\n👑 {FONDATORE_USERNAME}", parse_mode="Markdown")

# ============ BOOST CON PREZZI E TEMPO ============
@bot.message_handler(commands=['prezzi', 'boostprezzi'])
def prezzi(message):
    bot.send_message(message.chat.id, PREZZI_BOOST, parse_mode="Markdown")

@bot.message_handler(commands=['boost', 'addboost'])
def boost_cmd(message):
    # Solo fondatore
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può dare i Boost.\n\nVedi i prezzi con /prezzi\nContatta {FONDATORE_USERNAME} per comprare.", parse_mode="Markdown")
        return
    parts = message.text.split()
    # Uso: /boost <id> <tempo> Es: /boost 123456 7g /boost 123456 1m /boost 123456 24h /boost 123456 perm
    if len(parts) < 3:
        bot.send_message(message.chat.id, "⚡ *COME SI USA*\n\n`/boost <id> <tempo>`\n\n*Esempi:*\n`/boost 123456 24h` = 24 ore\n`/boost 123456 7g` = 7 giorni\n`/boost 123456 1m` = 1 mese\n`/boost 123456 3m` = 3 mesi\n`/boost 123456 perm` = permanente\n\nVedi prezzi: /prezzi", parse_mode="Markdown")
        return
    try:
        target = int(parts[1])
        tempo = parts[2].lower()
    except:
        bot.send_message(message.chat.id, "ID deve essere un numero.")
        return
    now = datetime.now()
    if tempo == "perm" or tempo == "permanente":
        scadenza = now + timedelta(days=365*10)
        label = "PERMANENTE 👑"
    elif tempo.endswith("h"):
        ore = int(tempo.replace("h", ""))
        scadenza = now + timedelta(hours=ore)
        label = f"{ore} ore"
    elif tempo.endswith("g"):
        giorni = int(tempo.replace("g", ""))
        scadenza = now + timedelta(days=giorni)
        label = f"{giorni} giorni"
    elif tempo.endswith("m"):
        mesi = int(tempo.replace("m", ""))
        scadenza = now + timedelta(days=mesi*30)
        label = f"{mesi} mesi"
    else:
        bot.send_message(message.chat.id, "Formato non valido.\nUsa: 24h / 7g / 1m / perm")
        return
    boosts[target] = {"qty": 1, "scadenza": scadenza, "label": label}
    bot.send_message(message.chat.id, f"✅ *BOOST ATTIVATO!* ⚡\n\n👤 ID: `{target}`\n⏳ Durata: *{label}*\n📅 Scade: *{scadenza.strftime('%d/%m/%Y %H:%M')}*\n👑 Da: {FONDATORE_USERNAME}", parse_mode="Markdown")
    try:
        bot.send_message(target, f"🎉 *HAI RICEVUTO UN BOOST!* ⚡\n\n⏳ Durata: *{label}*\n📅 Scade: *{scadenza.strftime('%d/%m/%Y %H:%M')}*\n👑 Da: {FONDATORE_USERNAME}\n\nUsa /myboost per controllare.", parse_mode="Markdown")
    except:
        pass

@bot.message_handler(commands=['remboost', 'togliBoost'])
def remboost(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME}")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /remboost <id>")
        return
    target = int(parts[1])
    if target in boosts:
        del boosts[target]
        bot.send_message(message.chat.id, f"➖ Boost tolto a `{target}`", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "Nessun boost per questo ID.")

@bot.message_handler(commands=['myboost'])
def myboost(message):
    uid = message.from_user.id
    b = boosts.get(uid)
    if not b:
        bot.send_message(message.chat.id, f"⚡ Hai *0* Boost\n\n💰 Compra con /prezzi\n📩 Contatta {FONDATORE_USERNAME}", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"⚡ *IL TUO BOOST*\n\n⏳ Durata: *{b['label']}*\n📅 Scade: *{b['scadenza'].strftime('%d/%m/%Y %H:%M')}*\n👑 Da: {FONDATORE_USERNAME}", parse_mode="Markdown")

# ============ ANNUNCI ============
@bot.message_handler(commands=['annuncio'])
def annuncio(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME}")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /annuncio <testo>")
        return
    testo = f"📢 *ANNUNCIO - SHOP CLUB ITA* 📢\n\n{parts[1]}\n\n⚡ Boost: /prezzi\n📩 {FONDATORE_USERNAME}"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

@bot.message_handler(commands=['annunci'])
def annunci(message):
    bot.send_message(message.chat.id, f"📢 *ANNUNCI*\n\n1. 🔥 Drop attivo\n2. ⚡ Boost: /prezzi\n3. 🏪 /mioshop per entrare\n\n📩 {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['info'])
def info(message):
    bot.send_message(message.chat.id, f"🇮🇹 *SHOP CLUB ITA*\n\n👑 {FONDATORE_USERNAME} (ID: {FONDATORE_ID})\n⚡ Boost solo da lui\n📩 Assistenza sempre lui", parse_mode="Markdown")

@bot.message_handler(commands=['supporto'])
def supporto(message):
    m = InlineKeyboardMarkup()
    m.add(InlineKeyboardButton("📩 @RexonResell", url="https://t.me/RexonResell"))
    bot.send_message(message.chat.id, f"📩 *ASSISTENZA*\n\n👑 Solo {FONDATORE_USERNAME} ti risponde\n🔗 https://t.me/RexonResell", parse_mode="Markdown", reply_markup=m)

@bot.callback_query_handler(func=lambda call: True)
def bottoni(call):
    d = call.data
    if d == "all_shop":
        shops(call.message)
    elif d == "vetrina_vinted":
        vetrina_vinted(call.message)
    elif d == "vetrina_completa":
        vetrina_completa(call.message)
    elif d == "crea_shop":
        bot.send_message(call.message.chat.id, "🏪 Scrivi /mioshop")
    elif d == "addprodotto":
        bot.send_message(call.message.chat.id, "👕 Scrivi /aggiungiprodotto")
    elif d == "boost":
        prezzi(call.message)
    elif d == "annunci":
        annunci(call.message)
    bot.answer_callback_query(call.id)

if __name__ == "__main__":
    keep_alive()
    print("Bot Shop Club Ita avviato - @RexonResell - Boost con prezzi")
    bot.infinity_polling()

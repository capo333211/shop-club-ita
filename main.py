import os
import json
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
from threading import Thread
from datetime import datetime, timedelta

TOKEN = "9129410193:AAG_58zvatQlJWowqrfy4lCGZILQ8b93-Ok"
FONDATORE_ID = 8555295746
FONDATORE_USERNAME = "@RexonResell"

bot = telebot.TeleBot(TOKEN)

# ============ SALVATAGGIO SU FILE - NON SI CANCELLA PIÙ ============
def carica(nome_file, default):
    try:
        if os.path.exists(nome_file):
            with open(nome_file, "r", encoding="utf-8") as f:
                return json.load(f)
    except:
        pass
    return default

def salva(nome_file, dati):
    with open(nome_file, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)

boosts = carica("boosts.json", {})
pending_shops = carica("pending.json", {})
approved_shops = carica("approved.json", {})
prodotti_vinted = carica("prodotti.json", [])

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
    b = boosts.get(str(u.id))
    boost_txt = "0 ⚡"
    if b:
        boost_txt = f"⚡ fino al {b.get('scadenza','')}"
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
        "👕 /aggiungiprodotto - + Prodotto\n"
        "👕 /vetrina - Vetrina Vinted\n"
        "✨ /vetrinacompleta\n"
        "🔍 /cerca <nome>\n\n"
        "⚡ /boost <id> <tempo> - Solo @RexonResell\n"
        "Es: /boost 123456 7g / 1m / 24h / perm\n"
        "/prezzi - Prezzi Boost\n"
        "/myboost\n\n"
        "📢 /annuncio - Solo @RexonResell\n"
        "📩 /supporto"
    )
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ CREA SHOP - 4 STEP ============
@bot.message_handler(commands=['mioshop'])
def mioshop(message):
    uid = str(message.from_user.id)
    if uid in approved_shops:
        bot.send_message(message.chat.id, f"✅ Shop *{approved_shops[uid]['nome']}* già approvato!\nVedi in /shops", parse_mode="Markdown")
        return
    if uid in pending_shops:
        bot.send_message(message.chat.id, f"⏳ In attesa...\n🏪 {pending_shops[uid]['nome']}", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, "🏪 *CREA SHOP - STEP 1/4* ✨\n\n*Nome del tuo shop?*\n\nEs: Rexon Vintage Store", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_nome_shop)

def step_nome_shop(message):
    uid = str(message.from_user.id)
    pending_shops[uid] = {"nome": message.text, "username": message.from_user.username or message.from_user.first_name, "foto": None, "prodotti": "", "descrizione": ""}
    salva("pending.json", pending_shops)
    bot.send_message(message.chat.id, f"🏪 *{message.text}* ✅\n\n*STEP 2/4* 📸\n\nManda foto logo / shop o scrivi *salta*", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_foto_shop)

def step_foto_shop(message):
    uid = str(message.from_user.id)
    if message.photo:
        pending_shops[uid]["foto"] = message.photo[-1].file_id
        salva("pending.json", pending_shops)
    elif not (message.text and message.text.lower() == "salta"):
        bot.send_message(message.chat.id, "Manda foto o scrivi *salta*")
        bot.register_next_step_handler(message, step_foto_shop)
        return
    bot.send_message(message.chat.id, "✅ Foto salvata\n\n*STEP 3/4* 📦\n\n*Cosa vendi in generale?*\n\nEs: Sneakers, Felpe, Vintage", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prodotti_shop)

def step_prodotti_shop(message):
    uid = str(message.from_user.id)
    pending_shops[uid]["prodotti"] = message.text
    salva("pending.json", pending_shops)
    bot.send_message(message.chat.id, "✅ Prodotti salvati\n\n*STEP 4/4* 📝 *ULTIMO STEP*\n\n*Scrivi la descrizione completa del tuo shop con tutto quello che vendi, prezzi e info.*\n\n*Esempio:*\n"
        "Ciao sono Rexon, vendo:\n"
        "• Nike Dunk Low - 89€\n"
        "• Stussy Hoodie - 75€ taglia M/L\n"
        "• Carhartt Jacket - 120€\n"
        "• Levi's 501 - 45€ taglia 32\n"
        "Spedizione 24h, pagamento PayPal / Bonifico, reso 14 giorni.\n"
        "Contattami per foto dettagliate!\n\n"
        "Scrivi ora la tua descrizione lunga 👇", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_descrizione_shop)

def step_descrizione_shop(message):
    uid = str(message.from_user.id)
    pending_shops[uid]["descrizione"] = message.text
    salva("pending.json", pending_shops)
    s = pending_shops[uid]
    # Anteprima per utente
    bot.send_message(message.chat.id, f"✅ *RICHIESTA INVIATA!* 🎉\n\n🏪 *{s['nome']}*\n📦 {s['prodotti']}\n\n📝 *La tua descrizione:*\n{s['descrizione']}\n\n⏳ In attesa di approvazione da {FONDATORE_USERNAME}\nTi avviso io appena ti approva!", parse_mode="Markdown")
    # Messaggio al fondatore CON BOTTONI - ORA FUNZIONA SICURO
    testo_fond = (
        f"🔔 *NUOVO SHOP DA APPROVARE!* 🔔\n\n"
        f"🏪 *{s['nome']}*\n"
        f"👤 @{s['username']} - ID `{uid}`\n"
        f"📦 *Vende:* {s['prodotti']}\n\n"
        f"📝 *DESCRIZIONE COMPLETA:*\n{s['descrizione']}\n\n"
        f"👇 *Clicca per approvare o rifiutare*"
    )
    m = InlineKeyboardMarkup()
    m.row(InlineKeyboardButton("✅ APPROVA", callback_data=f"approve_{uid}"), InlineKeyboardButton("❌ RIFIUTA", callback_data=f"reject_{uid}"))
    bot.send_message(FONDATORE_ID, testo_fond, parse_mode="Markdown", reply_markup=m)
    if s.get("foto"):
        bot.send_photo(FONDATORE_ID, s["foto"], caption=f"Foto shop {s['nome']}")

@bot.message_handler(commands=['stato'])
def stato(message):
    uid = str(message.from_user.id)
    if uid in approved_shops:
        bot.send_message(message.chat.id, "✅ Approvato! Sei in vetrina /shops")
    elif uid in pending_shops:
        bot.send_message(message.chat.id, "⏳ In attesa di @RexonResell")
    else:
        bot.send_message(message.chat.id, "Nessuno shop. Fai /mioshop")

# ============ APPROVAZIONE - COMANDO + BOTTONE ============
@bot.message_handler(commands=['approva'])
def approva_cmd(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, "⛔ Solo @RexonResell")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /approva <id>\nOppure clicca il bottone ✅ che ti arriva")
        return
    do_approva(str(parts[1]), message.chat.id)

def do_approva(uid, chat_id):
    if uid not in pending_shops:
        bot.send_message(chat_id, f"❌ Nessuno shop in attesa con ID {uid}\nUsa /pending per vedere la lista")
        return
    s = pending_shops.pop(uid)
    approved_shops[uid] = s
    salva("pending.json", pending_shops)
    salva("approved.json", approved_shops)
    bot.send_message(chat_id, f"✅ *{s['nome']}* APPROVATO!", parse_mode="Markdown")
    try:
        bot.send_message(int(uid), f"🎉 *APPROVATO!* 🎉\n\n🏪 *{s['nome']}* ora è in vetrina!\n\nVedi in /shops\n\nGrazie da {FONDATORE_USERNAME}", parse_mode="Markdown")
    except:
        bot.send_message(chat_id, "Shop approvato ma non sono riuscito a mandare messaggio all'utente (non ha mai startato il bot)")

@bot.message_handler(commands=['rifiuta'])
def rifiuta_cmd(message):
    if not is_fondatore(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /rifiuta <id>")
        return
    do_rifiuta(str(parts[1]), message.chat.id)

def do_rifiuta(uid, chat_id):
    if uid not in pending_shops:
        bot.send_message(chat_id, "Nessuno shop con questo ID")
        return
    s = pending_shops.pop(uid)
    salva("pending.json", pending_shops)
    bot.send_message(chat_id, f"❌ {s['nome']} rifiutato.")
    try:
        bot.send_message(int(uid), f"❌ Shop *{s['nome']}* non approvato.\nContatta {FONDATORE_USERNAME} per info e riprova con /mioshop", parse_mode="Markdown")
    except:
        pass

@bot.message_handler(commands=['pending'])
def pending(message):
    if not is_fondatore(message.from_user.id):
        return
    if not pending_shops:
        bot.send_message(message.chat.id, "✅ Nessuno in attesa. Tutto approvato!")
        return
    bot.send_message(message.chat.id, f"⏳ *IN ATTESA ({len(pending_shops)})*", parse_mode="Markdown")
    for uid, s in pending_shops.items():
        testo = f"🏪 *{s['nome']}*\n👤 @{s['username']} - ID `{uid}`\n📦 {s['prodotti']}\n📝 {s.get('descrizione','')[:200]}"
        m = InlineKeyboardMarkup()
        m.row(InlineKeyboardButton("✅ APPROVA", callback_data=f"approve_{uid}"), InlineKeyboardButton("❌ RIFIUTA", callback_data=f"reject_{uid}"))
        bot.send_message(message.chat.id, testo, parse_mode="Markdown", reply_markup=m)
        if s.get("foto"):
            bot.send_photo(message.chat.id, s["foto"], caption=f"Foto {s['nome']}")

# ============ VETRINA CORTA ============
@bot.message_handler(commands=['shops'])
def shops(message):
    if not approved_shops:
        bot.send_message(message.chat.id, "🏪 *Nessuno shop*\nFai /mioshop per essere il primo!", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"🏪 *SHOP ({len(approved_shops)})* ✨\n━━━━━━━━━━━━━━", parse_mode="Markdown")
    for uid, s in approved_shops.items():
        testo = f"🏪 *{s['nome']}*\n👤 @{s['username']} | 📦 {s['prodotti']}\n\n📝 {s.get('descrizione','')[:300]}"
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
    salva("prodotti.json", prodotti_vinted)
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
            testo = f"🏪 *{s['nome']}* | 👤 @{s['username']} | 📦 {s['prodotti']}\n📝 {s.get('descrizione','')[:200]}"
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
    bot.send_message(message.chat.id, "✨ Fine!\n🏪 /mioshop | 👕 /aggiungiprodotto | ⚡ /prezzi", parse_mode="Markdown")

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

# ============ BOOST ============
@bot.message_handler(commands=['prezzi'])
def prezzi(message):
    bot.send_message(message.chat.id, PREZZI_BOOST, parse_mode="Markdown")

@bot.message_handler(commands=['boost', 'addboost'])
def boost_cmd(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può dare i Boost.\n\nVedi /prezzi\nContatta {FONDATORE_USERNAME}", parse_mode="Markdown")
        return
    parts = message.text.split()
    if len(parts) < 3:
        bot.send_message(message.chat.id, "⚡ *USO*\n\n`/boost <id> <tempo>`\n\n`/boost 123456 24h`\n`/boost 123456 7g`\n`/boost 123456 1m`\n`/boost 123456 perm`", parse_mode="Markdown")
        return
    try:
        target = parts[1]
        tempo = parts[2].lower()
    except:
        return
    now = datetime.now()
    if tempo in ["perm", "permanente"]:
        scadenza = now + timedelta(days=365*10)
        label = "PERMANENTE 👑"
    elif tempo.endswith("h"):
        scadenza = now + timedelta(hours=int(tempo.replace("h","")))
        label = f"{tempo} ore"
    elif tempo.endswith("g"):
        scadenza = now + timedelta(days=int(tempo.replace("g","")))
        label = f"{tempo} giorni"
    elif tempo.endswith("m"):
        scadenza = now + timedelta(days=int(tempo.replace("m",""))*30)
        label = f"{tempo} mesi"
    else:
        bot.send_message(message.chat.id, "Usa: 24h / 7g / 1m / perm")
        return
    boosts[target] = {"qty": 1, "scadenza": scadenza.strftime("%d/%m/%Y %H:%M"), "label": label}
    salva("boosts.json", boosts)
    bot.send_message(message.chat.id, f"✅ *BOOST ATTIVATO!* ⚡\n\n👤 ID: `{target}`\n⏳ {label}\n📅 Scade: *{scadenza.strftime('%d/%m/%Y %H:%M')}*", parse_mode="Markdown")
    try:
        bot.send_message(int(target), f"🎉 *HAI RICEVUTO UN BOOST!* ⚡\n\n⏳ {label}\n📅 Scade: {scadenza.strftime('%d/%m/%Y %H:%M')}\n👑 Da: {FONDATORE_USERNAME}", parse_mode="Markdown")
    except:
        pass

@bot.message_handler(commands=['remboost'])
def remboost(message):
    if not is_fondatore(message.from_user.id):
        return
    parts = message.text.split()
    target = parts[1]
    if target in boosts:
        del boosts[target]
        salva("boosts.json", boosts)
        bot.send_message(message.chat.id, f"➖ Boost tolto a `{target}`", parse_mode="Markdown")

@bot.message_handler(commands=['myboost'])
def myboost(message):
    uid = str(message.from_user.id)
    b = boosts.get(uid)
    if not b:
        bot.send_message(message.chat.id, f"⚡ Hai *0* Boost\n\n💰 /prezzi\n📩 {FONDATORE_USERNAME}", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"⚡ *IL TUO BOOST*\n\n⏳ {b['label']}\n📅 Scade: *{b['scadenza']}*", parse_mode="Markdown")

@bot.message_handler(commands=['annuncio'])
def annuncio(message):
    if not is_fondatore(message.from_user.id):
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /annuncio <testo>")
        return
    bot.send_message(message.chat.id, f"📢 *ANNUNCIO - SHOP CLUB ITA* 📢\n\n{parts[1]}\n\n⚡ /prezzi\n📩 {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['annunci'])
def annunci(message):
    bot.send_message(message.chat.id, f"📢 *ANNUNCI*\n\n1. 🔥 Drop attivo\n2. ⚡ Boost: /prezzi\n3. 🏪 /mioshop\n\n📩 {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['info'])
def info(message):
    bot.send_message(message.chat.id, f"🇮🇹 *SHOP CLUB ITA*\n\n👑 {FONDATORE_USERNAME} (ID: {FONDATORE_ID})\n⚡ Boost solo da lui\n📩 Assistenza sempre lui", parse_mode="Markdown")

@bot.message_handler(commands=['supporto'])
def supporto(message):
    m = InlineKeyboardMarkup()
    m.add(InlineKeyboardButton("📩 @RexonResell", url="https://t.me/RexonResell"))
    bot.send_message(message.chat.id, f"📩 *ASSISTENZA*\n\n👑 Solo {FONDATORE_USERNAME} ti risponde", parse_mode="Markdown", reply_markup=m)

# ============ BOTTONI - APPROVAZIONE ORA FUNZIONA ============
@bot.callback_query_handler(func=lambda call: True)
def bottoni(call):
    d = call.data
    if d.startswith("approve_"):
        uid = d.replace("approve_", "")
        if not is_fondatore(call.from_user.id):
            bot.answer_callback_query(call.id, "Solo il Fondatore può approvare!")
            return
        do_approva(uid, call.message.chat.id)
        bot.answer_callback_query(call.id, "✅ Approvato!")
    elif d.startswith("reject_"):
        uid = d.replace("reject_", "")
        if not is_fondatore(call.from_user.id):
            bot.answer_callback_query(call.id, "Solo il Fondatore!")
            return
        do_rifiuta(uid, call.message.chat.id)
        bot.answer_callback_query(call.id, "❌ Rifiutato!")
    elif d == "all_shop":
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
    else:
        bot.answer_callback_query(call.id)

if __name__ == "__main__":
    keep_alive()
    print("Bot Shop Club Ita avviato - @RexonResell - Approvazione FIX")
    bot.infinity_polling()

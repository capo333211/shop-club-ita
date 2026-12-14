import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
from threading import Thread

# ============ CONFIG ============
TOKEN = "9129410193:AAG_58zvatQlJWowqrfy4lCGZILQ8b93-Ok"
FONDATORE_ID = 8555295746
FONDATORE_USERNAME = "@RexonResell"

bot = telebot.TeleBot(TOKEN)
boosts = {}
pending_shops = {}
approved_shops = {}
prodotti_vinted = []

# ============ SERVER UPTIMEROBOT ============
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

# ============ MENU ESTETICO ============
def menu_principale():
    m = InlineKeyboardMarkup()
    m.row(InlineKeyboardButton("🏪 TUTTI GLI SHOP", callback_data="all_shop"), InlineKeyboardButton("👕 VETRINA VINTED", callback_data="vetrina_vinted"))
    m.row(InlineKeyboardButton("✨ VETRINA COMPLETA", callback_data="vetrina_completa"))
    m.row(InlineKeyboardButton("🏪 CREA IL MIO SHOP", callback_data="crea_shop"), InlineKeyboardButton("👕 + PRODOTTO", callback_data="addprodotto"))
    m.row(InlineKeyboardButton("⚡ BOOST", callback_data="boost"), InlineKeyboardButton("📢 ANNUNCI", callback_data="annunci"))
    m.row(InlineKeyboardButton("👑 @RexonResell", url="https://t.me/RexonResell"))
    return m

# ============ START ============
@bot.message_handler(commands=['start'])
def start(message):
    u = message.from_user
    testo = (
        f"✨ *SHOP CLUB ITA* 🇮🇹 ✨\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"👋 Ciao *{u.first_name}*!\n"
        f"Benvenuto nel Club più esclusivo d'Italia.\n\n"
        f"🏪 *Tutti gli Shop* -> /shops\n"
        f"👕 *Vetrina Vinted* -> /vetrina\n"
        f"✨ *Vetrina Completa* -> /vetrinacompleta\n\n"
        f"🆔 ID: `{u.id}`\n"
        f"⚡ Boost: *{boosts.get(u.id, 0)}*\n"
        f"👑 Fondatore: {FONDATORE_USERNAME}\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👇 *Scegli dal menu*"
    )
    bot.send_message(message.chat.id, testo, parse_mode="Markdown", reply_markup=menu_principale())

@bot.message_handler(commands=['help'])
def help_cmd(message):
    testo = (
        "✨ *SHOP CLUB ITA - GUIDA* ✨\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🏪 *SHOP*\n"
        "/mioshop - Crea il tuo shop\n"
        "/shops - Vedi TUTTI gli shop approvati\n"
        "/stato - Vedi se sei approvato\n\n"
        "👕 *VETRINA VINTED*\n"
        "/aggiungiprodotto - Aggiungi prodotto Vinted\n"
        "/vetrina - Vetrina prodotti Vinted\n"
        "/vetrinacompleta - Shop + Prodotti insieme\n"
        "/prodotti - Lista prodotti\n"
        "/cerca <nome> - Cerca prodotto\n\n"
        "⚡ *BOOST SOLO @RexonResell*\n"
        "/addboost <id> <qta> - /remboost <id> <qta> - /myboost\n\n"
        "📢 /annuncio - Solo @RexonResell\n"
        "👑 /approva <id> - /rifiuta <id> - /pending\n\n"
        "📩 /supporto - Solo @RexonResell"
    )
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ CREA SHOP ============
@bot.message_handler(commands=['mioshop'])
def mioshop(message):
    uid = message.from_user.id
    if uid in approved_shops:
        s = approved_shops[uid]
        bot.send_message(message.chat.id, f"✅ *IL TUO SHOP È APPROVATO!* 🎉\n\n🏪 *{s['nome']}*\n📦 {s['prodotti']}\n\nÈ già in vetrina! Usa /shops", parse_mode="Markdown")
        return
    if uid in pending_shops:
        bot.send_message(message.chat.id, f"⏳ *In attesa di approvazione*\n\n🏪 {pending_shops[uid]['nome']}\n\nIl Fondatore {FONDATORE_USERNAME} lo sta controllando.", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, "🏪 *CREA IL TUO SHOP* ✨\n\nCome si chiama il tuo shop?\n\n*Esempio:* Rexon Vintage Store", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_nome_shop)

def step_nome_shop(message):
    uid = message.from_user.id
    pending_shops[uid] = {"nome": message.text, "username": message.from_user.username or "no-username", "foto": None, "prodotti": ""}
    bot.send_message(message.chat.id, f"Bello! 🏪 *{message.text}*\n\nOra manda una *FOTO* del tuo shop / logo.\n\nSe non hai foto scrivi *salta*", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_foto_shop)

def step_foto_shop(message):
    uid = message.from_user.id
    if message.photo:
        pending_shops[uid]["foto"] = message.photo[-1].file_id
        bot.send_message(message.chat.id, "📸 Foto salvata! Perfetto.\n\nOra scrivi cosa vendi:\n\n*Esempio:*\nNike Dunk, Stussy Hoodie, Carhartt Jacket", parse_mode="Markdown")
    elif message.text and message.text.lower() == "salta":
        bot.send_message(message.chat.id, "Ok, senza foto.\n\nOra scrivi cosa vendi:\n\n*Esempio:*\nNike Dunk, Stussy Hoodie", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "Manda una foto oppure scrivi *salta*")
        bot.register_next_step_handler(message, step_foto_shop)
        return
    bot.register_next_step_handler(message, step_prodotti_shop)

def step_prodotti_shop(message):
    uid = message.from_user.id
    pending_shops[uid]["prodotti"] = message.text
    s = pending_shops[uid]
    bot.send_message(message.chat.id, f"✅ *RICHIESTA INVIATA!* 🎉\n\n🏪 *{s['nome']}*\n📦 {s['prodotti']}\n\n⏳ Ora deve essere approvata da {FONDATORE_USERNAME}.", parse_mode="Markdown")
    testo_fond = f"🔔 *NUOVO SHOP DA APPROVARE!* 🔔\n\n🏪 Nome: *{s['nome']}*\n👤 @{s['username']} (ID: `{uid}`)\n📦 Prodotti: {s['prodotti']}\n\nPer approvare: `/approva {uid}`\nPer rifiutare: `/rifiuta {uid}`"
    bot.send_message(FONDATORE_ID, testo_fond, parse_mode="Markdown")
    if s["foto"]:
        bot.send_photo(FONDATORE_ID, s["foto"], caption=f"Foto shop {s['nome']}")

@bot.message_handler(commands=['stato'])
def stato(message):
    uid = message.from_user.id
    if uid in approved_shops:
        bot.send_message(message.chat.id, "✅ Sei APPROVATO! Il tuo shop è in vetrina.")
    elif uid in pending_shops:
        bot.send_message(message.chat.id, "⏳ In attesa di approvazione da @RexonResell")
    else:
        bot.send_message(message.chat.id, "Non hai ancora uno shop. Fai /mioshop")

@bot.message_handler(commands=['approva'])
def approva(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può approvare.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /approva <id>")
        return
    target = int(parts[1])
    if target not in pending_shops:
        bot.send_message(message.chat.id, "Nessuno shop in attesa con questo ID. Usa /pending")
        return
    s = pending_shops.pop(target)
    approved_shops[target] = s
    bot.send_message(message.chat.id, f"✅ Shop *{s['nome']}* approvato!", parse_mode="Markdown")
    bot.send_message(target, f"🎉 *CONGRATULAZIONI!* 🎉\n\nIl tuo shop *{s['nome']}* è stato APPROVATO da {FONDATORE_USERNAME} ✅\n\nOra sei in vetrina! Usa /shops", parse_mode="Markdown")

@bot.message_handler(commands=['rifiuta'])
def rifiuta(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può rifiutare.")
        return
    parts = message.text.split()
    target = int(parts[1])
    if target in pending_shops:
        s = pending_shops.pop(target)
        bot.send_message(message.chat.id, f"❌ Shop {s['nome']} rifiutato.")
        bot.send_message(target, f"❌ Il tuo shop *{s['nome']}* non è stato approvato.\nContatta {FONDATORE_USERNAME} e riprova con /mioshop", parse_mode="Markdown")

@bot.message_handler(commands=['pending'])
def pending(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, "Solo fondatore.")
        return
    if not pending_shops:
        bot.send_message(message.chat.id, "Nessuno shop in attesa.")
        return
    testo = "⏳ *SHOP IN ATTESA*\n\n"
    for uid, s in pending_shops.items():
        testo += f"🏪 {s['nome']} - @{s['username']} - ID `{uid}`\n📦 {s['prodotti']}\n\n"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ VEDI TUTTI GLI SHOP ============
@bot.message_handler(commands=['shops'])
def shops(message):
    if not approved_shops:
        bot.send_message(message.chat.id, "🏪 *NESSUNO SHOP ANCORA*\n\nNessuno shop approvato.\n\nSii il primo! Fai /mioshop", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"🏪 *TUTTI GLI SHOP - SHOP CLUB ITA* ✨\n━━━━━━━━━━━━━━━━━━\n\nCi sono *{len(approved_shops)}* shop approvati 👇", parse_mode="Markdown")
    for uid, s in approved_shops.items():
        testo = (
            f"🏪 *{s['nome']}*\n"
            f"👤 @{s['username']}\n"
            f"📦 {s['prodotti']}\n"
            f"🆔 ID Shop: `{uid}`\n"
            f"━━━━━━━━━━━━━━━━━━"
        )
        if s.get("foto"):
            bot.send_photo(message.chat.id, s["foto"], caption=testo, parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ PRODOTTO VINTED ============
@bot.message_handler(commands=['aggiungiprodotto'])
def add_prodotto_start(message):
    bot.send_message(message.chat.id, "👕 *AGGIUNGI PRODOTTO VINTED* ✨\n\nCome si chiama il prodotto?\n\n*Esempio:* Nike Dunk Low Panda", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_nome)

def step_prod_nome(message):
    bot.send_message(message.chat.id, "Ottimo! 👌\n\nChe *taglia* è?\n\n*Esempio:* 42, M, L, Unica", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_taglia, message.text)

def step_prod_taglia(message, nome):
    bot.send_message(message.chat.id, "Perfetto!\n\nChe *prezzo*?\n\n*Esempio:* 89€", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_prezzo, nome, message.text)

def step_prod_prezzo(message, nome, taglia):
    bot.send_message(message.chat.id, "Quasi fatto! 🔥\n\nIncolla il *link Vinted* del prodotto:", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_link, nome, taglia, message.text)

def step_prod_link(message, nome, taglia, prezzo):
    bot.send_message(message.chat.id, "Ultimo passo! 📸\n\nManda una *foto* del prodotto oppure scrivi *salta*", parse_mode="Markdown")
    bot.register_next_step_handler(message, step_prod_foto, nome, taglia, prezzo, message.text)

def step_prod_foto(message, nome, taglia, prezzo, link):
    foto = None
    if message.photo:
        foto = message.photo[-1].file_id
    prod = {"nome": nome, "taglia": taglia, "prezzo": prezzo, "link": link, "foto": foto, "user": f"@{message.from_user.username or message.from_user.first_name}"}
    prodotti_vinted.append(prod)
    testo = f"✅ *PRODOTTO AGGIUNTO!* 🎉\n\n👕 *{nome}*\n📏 Taglia: *{taglia}*\n💰 Prezzo: *{prezzo}*\n🔗 Link: {link}\n👤 Venditore: {prod['user']}\n\nÈ ora in vetrina! Usa /vetrina"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")
    if foto:
        bot.send_photo(message.chat.id, foto, caption=f"👕 {nome} - {taglia} - {prezzo}")

# ============ VETRINA PRODOTTI VINTED ============
@bot.message_handler(commands=['vetrina', 'prodotti'])
def vetrina_vinted(message):
    if not prodotti_vinted:
        bot.send_message(message.chat.id, "👕 *VETRINA VUOTA*\n\nNessun prodotto ancora.\n\nAggiungine uno con /aggiungiprodotto", parse_mode="Markdown")
        return
    bot.send_message(message.chat.id, f"👕 *VETRINA VINTED - SHOP CLUB ITA* ✨\n━━━━━━━━━━━━━━━━━━\n\nCi sono *{len(prodotti_vinted)}* prodotti 👇", parse_mode="Markdown")
    for p in prodotti_vinted[-20:]:
        testo = (
            f"👕 *{p['nome']}*\n"
            f"📏 Taglia: *{p['taglia']}* | 💰 *{p['prezzo']}*\n"
            f"👤 Venditore: {p['user']}\n"
            f"🔗 {p['link']}\n"
            f"━━━━━━━━━━━━━━━━━━"
        )
        if p.get("foto"):
            bot.send_photo(message.chat.id, p["foto"], caption=testo, parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ VETRINA COMPLETA - SHOP + PRODOTTI ============
@bot.message_handler(commands=['vetrinacompleta'])
def vetrina_completa(message):
    bot.send_message(message.chat.id, "✨ *VETRINA COMPLETA - SHOP CLUB ITA* ✨\n━━━━━━━━━━━━━━━━━━", parse_mode="Markdown")
    # 1. SHOP
    if approved_shops:
        bot.send_message(message.chat.id, f"🏪 *TUTTI GLI SHOP ({len(approved_shops)})* 👇", parse_mode="Markdown")
        for uid, s in approved_shops.items():
            testo = f"🏪 *{s['nome']}*\n👤 @{s['username']}\n📦 {s['prodotti']}\n━━━━━━━━━━━━━━━━━━"
            if s.get("foto"):
                bot.send_photo(message.chat.id, s["foto"], caption=testo, parse_mode="Markdown")
            else:
                bot.send_message(message.chat.id, testo, parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "🏪 Nessuno shop approvato ancora. Fai /mioshop", parse_mode="Markdown")
    # 2. PRODOTTI
    if prodotti_vinted:
        bot.send_message(message.chat.id, f"👕 *TUTTI I PRODOTTI VINTED ({len(prodotti_vinted)})* 👇", parse_mode="Markdown")
        for p in prodotti_vinted[-20:]:
            testo = f"👕 *{p['nome']}*\n📏 {p['taglia']} | 💰 {p['prezzo']}\n👤 {p['user']}\n🔗 {p['link']}\n━━━━━━━━━━━━━━━━━━"
            if p.get("foto"):
                bot.send_photo(message.chat.id, p["foto"], caption=testo, parse_mode="Markdown")
            else:
                bot.send_message(message.chat.id, testo, parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "👕 Nessun prodotto Vinted ancora. Fai /aggiungiprodotto", parse_mode="Markdown")
    bot.send_message(message.chat.id, f"✨ Fine vetrina!\n\n🏪 Crea shop: /mioshop\n👕 Aggiungi prodotto: /aggiungiprodotto\n👑 Fondatore: {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['cerca'])
def cerca(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Scrivi: /cerca nike")
        return
    q = parts[1].lower()
    trovati = [p for p in prodotti_vinted if q in p['nome'].lower()]
    if not trovati:
        bot.send_message(message.chat.id, f"🔎 Nessun prodotto trovato per *{q}*.\n\nProva /vetrina", parse_mode="Markdown")
        return
    testo = f"🔎 *TROVATI {len(trovati)} PRODOTTI*\n\n"
    for p in trovati:
        testo += f"👕 *{p['nome']}* - {p['taglia']} - {p['prezzo']}\n🔗 {p['link']}\n\n"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

# ============ SHOP / DROP ============
@bot.message_handler(commands=['shop'])
def shop(message):
    bot.send_message(message.chat.id, f"🛍️ *SHOP CLUB ITA*\n\n🏪 Tutti gli shop: /shops\n👕 Vetrina Vinted: /vetrina\n✨ Tutto insieme: /vetrinacompleta\n\nPer creare il tuo shop: /mioshop\n\n👑 {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['drop'])
def drop(message):
    bot.send_message(message.chat.id, f"🔥 *ULTIMO DROP*\n\n• Jordan 4 Retro - €140\n• Nike Air Force 1 - €70\n• Vintage Levi's 501 - €45\n\n👑 {FONDATORE_USERNAME}", parse_mode="Markdown")

# ============ BOOST SOLO REXON ============
@bot.message_handler(commands=['addboost'])
def addboost(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può mettere i boost.")
        return
    parts = message.text.split()
    if len(parts) < 3:
        bot.send_message(message.chat.id, "Uso: /addboost <id> <quantità>")
        return
    target = int(parts[1]); qty = int(parts[2])
    boosts[target] = boosts.get(target, 0) + qty
    bot.send_message(message.chat.id, f"✅ {FONDATORE_USERNAME} ha aggiunto {qty} ⚡ Boost a `{target}`\nTotale: {boosts[target]} ⚡", parse_mode="Markdown")

@bot.message_handler(commands=['remboost'])
def remboost(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può togliere i boost.")
        return
    parts = message.text.split()
    target = int(parts[1]); qty = int(parts[2])
    boosts[target] = max(0, boosts.get(target, 0) - qty)
    bot.send_message(message.chat.id, f"➖ Tolti {qty} Boost a {target}. Totale: {boosts[target]}")

@bot.message_handler(commands=['myboost'])
def myboost(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, f"⚡ Hai *{boosts.get(uid, 0)}* Boost\n\nPer averne altri scrivi a {FONDATORE_USERNAME}", parse_mode="Markdown")

# ============ ANNUNCI ============
@bot.message_handler(commands=['annuncio'])
def annuncio(message):
    if not is_fondatore(message.from_user.id):
        bot.send_message(message.chat.id, f"⛔ Solo {FONDATORE_USERNAME} può fare annunci.")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Uso: /annuncio <testo>")
        return
    testo = f"📢 *ANNUNCIO UFFICIALE - SHOP CLUB ITA* 📢\n\n{parts[1]}\n\n⚡ Boost solo da {FONDATORE_USERNAME}\n📩 Assistenza: {FONDATORE_USERNAME}"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

@bot.message_handler(commands=['annunci'])
def annunci(message):
    bot.send_message(message.chat.id, f"📢 *ULTIMI ANNUNCI*\n\n1. 🔥 Drop settimanale attivo\n2. ⚡ Boost da {FONDATORE_USERNAME}\n3. 🏪 Crea il tuo shop con /mioshop\n\n📩 Assistenza: {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['info'])
def info(message):
    bot.send_message(message.chat.id, f"🇮🇹 *SHOP CLUB ITA*\n\n👑 Fondatore: {FONDATORE_USERNAME} (ID: {FONDATORE_ID})\n⚡ Boost solo da {FONDATORE_USERNAME}\n📩 Assistenza sempre {FONDATORE_USERNAME}\n🏪 Shop approvati dal fondatore", parse_mode="Markdown")

@bot.message_handler(commands=['supporto'])
def supporto(message):
    m = InlineKeyboardMarkup()
    m.add(InlineKeyboardButton("📩 SCRIVI A @RexonResell", url="https://t.me/RexonResell"))
    bot.send_message(message.chat.id, f"📩 *ASSISTENZA*\n\n👑 Solo {FONDATORE_USERNAME} ti risponde\n🔗 https://t.me/RexonResell", parse_mode="Markdown", reply_markup=m)

# ============ BOTTONI ============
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
        bot.send_message(call.message.chat.id, "🏪 Scrivi /mioshop per creare il tuo shop")
    elif d == "addprodotto":
        bot.send_message(call.message.chat.id, "👕 Scrivi /aggiungiprodotto per aggiungere un prodotto Vinted")
    elif d == "boost":
        bot.send_message(call.message.chat.id, f"⚡ I Boost li dà SOLO {FONDATORE_USERNAME}.\nScrivi /myboost")
    elif d == "annunci":
        annunci(call.message)
    bot.answer_callback_query(call.id)

if __name__ == "__main__":
    keep_alive()
    print("Bot Shop Club Ita avviato - @RexonResell - Shop + Vetrina Vinted")
    bot.infinity_polling()

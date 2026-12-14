TOKEN = "9129410193:AAG_58zvatQlJWowqrfy4lCGZILQ8b93-Ok"
# BOT: SHOP CLUB ITA
# @ShopClubItaBot
# - Pubblicare GRATIS
# - /cerca cerca SOLO articoli pubblicati nel bot
# - Boost A PAGAMENTO
# - Sezione SHOP venditori
# NO Vinted, NO ricerca esterna

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import json, os, datetime, re

bot = telebot.TeleBot(TOKEN)
ADMIN_ID = 0  # metti il tuo ID Telegram, es: 123456789

DB_FILE = "db.json"

# PREZZI BOOST - UFFICIALI SHOP CLUB ITA
PREZZI_BOOST = {
    "24": "0,99€ - 24h",
    "3": "1,99€ - 3 giorni",
    "7": "3,99€ - 7 giorni",
    "shop": "7,99€ - Shop 30 giorni"
}

# ================= DATABASE =================
def load():
    if not os.path.exists(DB_FILE):
        json.dump({"articoli": [], "shops": [], "utenti": {}, "next_id": 1}, open(DB_FILE, "w"), indent=2)
    return json.load(open(DB_FILE))

def save(d):
    json.dump(d, open(DB_FILE, "w"), indent=2)

def get_user(user_id):
    d = load()
    uid = str(user_id)
    if uid not in d["utenti"]:
        d["utenti"][uid] = {"articoli": [], "shop": None, "boost_attivi": 0, "data_iscrizione": str(datetime.date.today())}
        save(d)
    return d["utenti"][uid]

CATEGORIE = ["👟 Sneaker", "👕 Streetwear", "👖 Pantaloni", "🧥 Giubbotti", "🧢 Cappelli / Accessori", "📱 Elettronica", "⚽ Altro"]
user_state = {}

# ================= TASTIERE =================
def tastiera_home():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("🔍 /cerca - Cerca nel catalogo", callback_data="cerca"))
    kb.add(InlineKeyboardButton("🛍️ Vedi tutto il catalogo", callback_data="catalogo"))
    kb.add(InlineKeyboardButton("📦 Pubblica articolo - GRATIS", callback_data="pubblica"))
    kb.add(InlineKeyboardButton("🚀 Boost articolo - A PAGAMENTO", callback_data="boost_menu"))
    kb.add(InlineKeyboardButton("🏪 Cerca Shop", callback_data="cerca_shop"))
    kb.add(InlineKeyboardButton("🏪 Apri il tuo Shop", callback_data="apri_shop"))
    kb.add(InlineKeyboardButton("👤 Il mio profilo", callback_data="profilo"))
    kb.add(InlineKeyboardButton("❓ Come funziona", callback_data="aiuto"))
    return kb

def tastiera_categorie(prefisso="cat"):
    kb = InlineKeyboardMarkup(row_width=2)
    for c in CATEGORIE:
        kb.add(InlineKeyboardButton(c, callback_data=f"{prefisso}:{c}"))
    kb.add(InlineKeyboardButton("⬅️ Torna indietro", callback_data="home"))
    return kb

def tastiera_articolo(art_id, venditore_id):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💬 Contatta venditore", callback_data=f"contatta:{venditore_id}:{art_id}"))
    kb.add(InlineKeyboardButton("🚀 Metti in evidenza con Boost", callback_data=f"boost_art:{art_id}"))
    kb.add(InlineKeyboardButton("🏪 Vedi lo Shop del venditore", callback_data=f"vedi_shop:{venditore_id}"))
    kb.add(InlineKeyboardButton("⬅️ Torna al catalogo", callback_data="catalogo"))
    return kb

# ================= START / HOME =================
@bot.message_handler(commands=['start'])
def start(m):
    get_user(m.from_user.id)
    bot.send_message(m.chat.id,
        "Benvenuto su *SHOP CLUB ITA* 🇮🇹\n"
        "@ShopClubItaBot\n\n"
        "Il marketplace dentro Telegram.\n\n"
        "📦 *Pubblicare è GRATIS*\n"
        "🔍 */cerca* cerca solo quello che è stato pubblicato qui\n"
        "🚀 *Boost* = a pagamento, vai in alto e in evidenza\n"
        "🏪 *Shop* = apri il tuo negozio e di cosa vendi\n\n"
        "Scegli cosa fare:",
        parse_mode="Markdown", reply_markup=tastiera_home())

@bot.callback_query_handler(func=lambda c: c.data == "home")
def home(c):
    bot.edit_message_text("Cosa vuoi fare? 👇", c.message.chat.id, c.message.message_id, reply_markup=tastiera_home())

@bot.callback_query_handler(func=lambda c: c.data == "aiuto")
def aiuto(c):
    bot.send_message(c.message.chat.id,
        "❓ *COME FUNZIONA SHOP CLUB ITA*\n\n"
        "1️⃣ *Se vuoi VENDERE:*\n"
        "Premi 📦 Pubblica articolo - GRATIS\n"
        "Mandami foto + nome + prezzo + taglia + categoria\n"
        "Il tuo articolo va nel catalogo e lo vedono TUTTI\n\n"
        "2️⃣ *Se vuoi COMPRARE:*\n"
        "Premi 🔍 /cerca e scrivi cosa cerchi\n"
        "Il bot ti mostra solo articoli pubblicati qui dentro\n"
        "Contatti il venditore e vi mettete d'accordo\n\n"
        "3️⃣ *Se vuoi VENDERE PRIMA:*\n"
        "Prendi il 🚀 Boost, il tuo articolo va in alto e in evidenza\n"
        "Prezzi: 24h 0,99€ / 3 giorni 1,99€ / 7 giorni 3,99€\n\n"
        "4️⃣ *Se hai uno SHOP:*\n"
        "Apri il tuo Shop, metti nome + cosa vendi\n"
        "Boost Shop 30 giorni 7,99€ = tutto lo shop in evidenza",
        parse_mode="Markdown", reply_markup=tastiera_home())

# ================= PROFILO =================
@bot.callback_query_handler(func=lambda c: c.data == "profilo")
def profilo(c):
    d = load()
    uid = str(c.from_user.id)
    user = get_user(c.from_user.id)
    miei = [a for a in d["articoli"] if str(a["venditore"]) == uid]
    testo = f"👤 *IL TUO PROFILO - SHOP CLUB ITA*\n\n"
    testo += f"Articoli pubblicati: {len(miei)}\n"
    testo += f"Shop: {user['shop'] if user['shop'] else 'Non hai ancora uno Shop'}\n"
    testo += f"Boost attivi: {user['boost_attivi']}\n"
    testo += f"Iscritto dal: {user['data_iscrizione']}\n\n"
    if miei:
        testo += "📦 *I TUOI ARTICOLI:*\n"
        for a in miei:
            stato = "🚀 BOOST" if a["boost"] else "✅ Pubblico"
            testo += f"\nID {a['id']} - {a['nome']} - {a['prezzo_testo']} - {stato}"
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("📦 Pubblica un altro articolo - GRATIS", callback_data="pubblica"))
    kb.add(InlineKeyboardButton("🗑️ Cancella un articolo", callback_data="cancella_menu"))
    kb.add(InlineKeyboardButton("⬅️ Home", callback_data="home"))
    bot.send_message(c.message.chat.id, testo, parse_mode="Markdown", reply_markup=kb)

# ================= PUBBLICA GRATIS =================
@bot.callback_query_handler(func=lambda c: c.data == "pubblica")
def pubblica_start(c):
    bot.send_message(c.message.chat.id,
        "📦 *PUBBLICA GRATIS - Passo 1/4*\n\nMandami la FOTO dell'articolo.\nSe non hai foto, scrivi 'no'",
        parse_mode="Markdown")
    user_state[c.from_user.id] = {"step": "foto", "dati": {}}
    bot.register_next_step_handler(c.message, pubblica_foto)

def pubblica_foto(m):
    st = user_state.get(m.from_user.id)
    if not st: return
    if m.photo:
        st["dati"]["foto"] = m.photo[-1].file_id
    else:
        st["dati"]["foto"] = None
    bot.send_message(m.chat.id, "Passo 2/4 - Scrivi il NOME dell'articolo.\nEsempio: Nike Dunk Low Panda")
    bot.register_next_step_handler(m, pubblica_nome)

def pubblica_nome(m):
    st = user_state.get(m.from_user.id)
    st["dati"]["nome"] = m.text
    bot.send_message(m.chat.id, "Passo 3/4 - Scrivi PREZZO e TAGLIA.\nEsempio: 60€ - Taglia 42")
    bot.register_next_step_handler(m, pubblica_prezzo)

def pubblica_prezzo(m):
    st = user_state.get(m.from_user.id)
    st["dati"]["prezzo_testo"] = m.text
    nums = re.findall(r"\d+", m.text)
    st["dati"]["prezzo"] = int(nums[0]) if nums else 0
    bot.send_message(m.chat.id, "Passo 4/4 - Scegli la CATEGORIA:", reply_markup=tastiera_categorie("pub_cat"))
    user_state[m.from_user.id] = st

@bot.callback_query_handler(func=lambda c: c.data.startswith("pub_cat:"))
def pubblica_categoria(c):
    cat = c.data.split(":", 1)[1]
    st = user_state.get(c.from_user.id)
    if not st: return
    d = load()
    nuovo_id = d["next_id"]
    d["next_id"] += 1
    articolo = {
        "id": nuovo_id,
        "venditore": c.from_user.id,
        "venditore_nome": c.from_user.username or c.from_user.first_name,
        "nome": st["dati"]["nome"],
        "prezzo": st["dati"]["prezzo"],
        "prezzo_testo": st["dati"]["prezzo_testo"],
        "categoria": cat,
        "foto": st["dati"].get("foto"),
        "boost": False,
        "data": str(datetime.date.today()),
        "testo": f"{st['dati']['nome']} {st['dati']['prezzo_testo']} {cat}"
    }
    d["articoli"].append(articolo)
    save(d)
    user_state.pop(c.from_user.id, None)
    testo = f"✅ *ARTICOLO PUBBLICATO GRATIS!*\n\n📦 {articolo['nome']}\n💰 {articolo['prezzo_testo']}\n📂 {cat}\n🆔 ID: {nuovo_id}\n\nOra è nel catalogo di @ShopClubItaBot, tutti possono trovarlo con /cerca.\nVuoi metterlo in evidenza?"
    bot.send_message(c.message.chat.id, testo, parse_mode="Markdown", reply_markup=tastiera_articolo(nuovo_id, c.from_user.id))

# ================= CANCELLA =================
@bot.callback_query_handler(func=lambda c: c.data == "cancella_menu")
def cancella_menu(c):
    d = load()
    miei = [a for a in d["articoli"] if a["venditore"] == c.from_user.id]
    if not miei:
        bot.send_message(c.message.chat.id, "Non hai articoli da cancellare.")
        return
    kb = InlineKeyboardMarkup()
    for a in miei:
        kb.add(InlineKeyboardButton(f"🗑️ {a['nome']} - {a['prezzo_testo']}", callback_data=f"del:{a['id']}"))
    bot.send_message(c.message.chat.id, "Scegli l'articolo da cancellare:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("del:"))
def cancella_articolo(c):
    art_id = int(c.data.split(":")[1])
    d = load()
    d["articoli"] = [a for a in d["articoli"] if not (a["id"] == art_id and a["venditore"] == c.from_user.id)]
    save(d)
    bot.send_message(c.message.chat.id, "🗑️ Articolo cancellato.")

# ================= CERCA SOLO NEL BOT =================
@bot.message_handler(commands=['cerca'])
def cerca_cmd(m):
    bot.send_message(m.chat.id,
        "🔍 *CERCA NEL CATALOGO - SHOP CLUB ITA*\n\nScrivi cosa cerchi, esempio:\n`Nike Dunk 42`\n`Jordan 1`\n`Felpa Supreme`\n\nCerco SOLO tra gli articoli pubblicati qui nel bot.",
        parse_mode="Markdown")
    bot.register_next_step_handler(m, cerca_articolo)

@bot.callback_query_handler(func=lambda c: c.data == "cerca")
def cerca_btn(c):
    bot.send_message(c.message.chat.id, "🔍 Scrivi cosa cerchi nel catalogo:")
    bot.register_next_step_handler(c.message, cerca_articolo)

def cerca_articolo(m):
    if m.text.startswith("/"):
        return
    d = load()
    query = m.text.lower()
    parole = query.split()
    trovati = []
    for a in d["articoli"]:
        testo_basso = a["testo"].lower()
        if any(p in testo_basso for p in parole):
            trovati.append(a)
    if not trovati:
        bot.send_message(m.chat.id, f"❌ Nessun articolo trovato per '{m.text}'\nProva un'altra parola, o guarda tutto il catalogo.", reply_markup=tastiera_home())
        return
    trovati = sorted(trovati, key=lambda x: (not x["boost"], x["prezzo"]))
    bot.send_message(m.chat.id, f"🔍 Trovati {len(trovati)} articoli per '{m.text}':\n(Prima quelli con Boost 🚀)")
    for a in trovati[:10]:
        manda_articolo(m.chat.id, a)

def manda_articolo(chat_id, a):
    pref = "🚀 *IN EVIDENZA - BOOST*\n" if a["boost"] else ""
    testo = f"{pref}📦 *{a['nome']}*\n💰 {a['prezzo_testo']}\n📂 {a['categoria']}\n🏪 Venditore: @{a['venditore_nome']}\n🆔 ID: {a['id']}"
    kb = tastiera_articolo(a["id"], a["venditore"])
    if a.get("foto"):
        bot.send_photo(chat_id, a["foto"], caption=testo, parse_mode="Markdown", reply_markup=kb)
    else:
        bot.send_message(chat_id, testo, parse_mode="Markdown", reply_markup=kb)

# ================= CATALOGO =================
@bot.callback_query_handler(func=lambda c: c.data == "catalogo")
def catalogo(c):
    d = load()
    if not d["articoli"]:
        bot.send_message(c.message.chat.id, "Catalogo ancora vuoto. Pubblica il primo articolo GRATIS!")
        return
    bot.send_message(c.message.chat.id, "🛍️ *TUTTO IL CATALOGO - SHOP CLUB ITA*\nPrima quelli con Boost 🚀", parse_mode="Markdown")
    articoli = sorted(d["articoli"], key=lambda x: (not x["boost"], x["prezzo"]))
    for a in articoli[:15]:
        manda_articolo(c.message.chat.id, a)

# ================= CONTATTA =================
@bot.callback_query_handler(func=lambda c: c.data.startswith("contatta:"))
def contatta(c):
    _, vend_id, art_id = c.data.split(":")
    bot.send_message(c.message.chat.id,
        f"💬 Per comprare questo articolo scrivi al venditore in privato:\n\n"
        f"Clicca sul nome del venditore nell'articolo, oppure cerca l'ID {art_id} e digli che vieni da Shop Club Ita.\n\n"
        f"Non pagare mai prima di aver visto foto e accordo chiaro!")

# ================= BOOST A PAGAMENTO - PREZZI NUOVI =================
@bot.callback_query_handler(func=lambda c: c.data == "boost_menu")
def boost_menu(c):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🚀 Boost 24h - 0,99€", callback_data="boost_24"))
    kb.add(InlineKeyboardButton("🔥 Boost 3 giorni - 1,99€", callback_data="boost_3"))
    kb.add(InlineKeyboardButton("👑 Boost 7 giorni - 3,99€", callback_data="boost_7"))
    kb.add(InlineKeyboardButton("🏪 Boost Shop 30 giorni - 7,99€", callback_data="boost_shop"))
    kb.add(InlineKeyboardButton("⬅️ Home", callback_data="home"))
    bot.send_message(c.message.chat.id,
        "🚀 *BOOST A PAGAMENTO - SHOP CLUB ITA*\n\n"
        "Cosa fa il Boost?\n"
        "✅ Il tuo articolo va PRIMO nel /cerca\n"
        "✅ Va PRIMO nel catalogo\n"
        "✅ Scritta 🚀 IN EVIDENZA\n"
        "✅ Lo vedono tutti prima degli altri\n\n"
        "Pubblicare resta GRATIS, il Boost è solo per vendere prima.\n\n"
        "Prezzi:\n"
        "🚀 24h = 0,99€\n"
        "🔥 3 giorni = 1,99€\n"
        "👑 7 giorni = 3,99€\n"
        "🏪 Shop 30 giorni = 7,99€\n\n"
        "Scegli la durata:",
        parse_mode="Markdown", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("boost_") and not c.data.startswith("boost_art"))
def paga_boost(c):
    chiave = c.data.replace("boost_", "")
    bot.send_message(c.message.chat.id,
        f"Hai scelto Boost {PREZZI_BOOST.get(chiave, chiave)}\n\n"
        f"Per attivarlo:\n"
        f"1. Scrivi a @TUO_NOME\n"
        f"2. Digli ID articolo + durata\n"
        f"3. Paga con Satispay / PayPal\n\n"
        f"Appena paghi, ti mettiamo subito l'articolo in evidenza ✅")

@bot.callback_query_handler(func=lambda c: c.data.startswith("boost_art:"))
def boost_singolo(c):
    art_id = c.data.split(":")[1]
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🚀 24h - 0,99€", callback_data="boost_24"))
    kb.add(InlineKeyboardButton("🔥 3 giorni - 1,99€", callback_data="boost_3"))
    kb.add(InlineKeyboardButton("👑 7 giorni - 3,99€", callback_data="boost_7"))
    bot.send_message(c.message.chat.id,
        f"Vuoi mettere in evidenza l'articolo ID {art_id}?\nScegli la durata 👇", reply_markup=kb)

# ================= SHOP VENDITORI =================
@bot.callback_query_handler(func=lambda c: c.data == "apri_shop")
def apri_shop_start(c):
    bot.send_message(c.message.chat.id,
        "🏪 *APRI IL TUO SHOP - Passo 1/2*\n\nScrivi il NOME del tuo Shop.\nEsempio: Cristian Store",
        parse_mode="Markdown")
    bot.register_next_step_handler(c.message, apri_shop_nome)

def apri_shop_nome(m):
    user_state[m.from_user.id] = {"shop_nome": m.text}
    bot.send_message(m.chat.id,
        "Passo 2/2 - Ora dimmi COSA VENDI.\n\nEsempio:\nVendo solo Nike, Jordan e streetwear, taglie 40-45. Spedisco in tutta Italia.")
    bot.register_next_step_handler(m, apri_shop_descrizione)

def apri_shop_descrizione(m):
    st = user_state.get(m.from_user.id, {})
    nome = st.get("shop_nome", "Shop senza nome")
    d = load()
    d["shops"] = [s for s in d["shops"] if s["user"] != m.from_user.id]
    nuovo_shop = {
        "user": m.from_user.id,
        "nome": nome,
        "descrizione": m.text,
        "username": m.from_user.username or m.from_user.first_name,
        "articoli": len([a for a in d["articoli"] if a["venditore"] == m.from_user.id]),
        "boost_shop": False
    }
    d["shops"].append(nuovo_shop)
    uid = str(m.from_user.id)
    if uid in d["utenti"]:
        d["utenti"][uid]["shop"] = nome
    save(d)
    user_state.pop(m.from_user.id, None)
    bot.send_message(m.chat.id,
        f"✅ *SHOP CREATO!*\n\n🏪 {nome}\n📝 {m.text}\n\nOra la gente può cercare il tuo Shop e vedere tutti i tuoi articoli insieme.\nVuoi metterlo in evidenza con Boost Shop 30 giorni - 7,99€?",
        parse_mode="Markdown", reply_markup=tastiera_home())

@bot.callback_query_handler(func=lambda c: c.data == "cerca_shop")
def cerca_shop_menu(c):
    bot.send_message(c.message.chat.id, "🏪 Scrivi il nome dello Shop o cosa vende, esempio: Nike / Jordan / streetwear")
    bot.register_next_step_handler(c.message, cerca_shop_fai)

def cerca_shop_fai(m):
    d = load()
    q = m.text.lower()
    trovati = [s for s in d["shops"] if q in s["nome"].lower() or q in s["descrizione"].lower()]
    if not trovati:
        bot.send_message(m.chat.id, f"❌ Nessuno Shop trovato per '{m.text}'")
        return
    trovati = sorted(trovati, key=lambda x: not x.get("boost_shop", False))
    for s in trovati:
        articoli_shop = [a for a in d["articoli"] if a["venditore"] == s["user"]]
        pref = "🏪🚀 SHOP IN EVIDENZA\n" if s.get("boost_shop") else ""
        testo = f"{pref}🏪 *{s['nome']}*\n📝 {s['descrizione']}\n👤 @{s['username']}\n📦 Articoli: {len(articoli_shop)}"
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("🛍️ Vedi articoli di questo Shop", callback_data=f"vedi_shop:{s['user']}"))
        bot.send_message(m.chat.id, testo, parse_mode="Markdown", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("vedi_shop:"))
def vedi_shop(c):
    vend_id = int(c.data.split(":")[1])
    d = load()
    articoli = [a for a in d["articoli"] if a["venditore"] == vend_id]
    if not articoli:
        bot.send_message(c.message.chat.id, "Questo Shop non ha ancora articoli pubblicati.")
        return
    bot.send_message(c.message.chat.id, f"🛍️ Articoli di questo Shop:")
    for a in articoli:
        manda_articolo(c.message.chat.id, a)

# ================= ADMIN =================
@bot.message_handler(commands=['attivaboost'])
def attiva_boost(m):
    if m.from_user.id != ADMIN_ID:
        return
    try:
        art_id = int(m.text.split()[1])
        d = load()
        for a in d["articoli"]:
            if a["id"] == art_id:
                a["boost"] = True
        save(d)
        bot.send_message(m.chat.id, f"✅ Boost attivato per articolo {art_id}")
    except:
        bot.send_message(m.chat.id, "Uso: /attivaboost ID_ARTICOLO")

@bot.message_handler(commands=['togliBoost'])
def togli_boost(m):
    if m.from_user.id != ADMIN_ID:
        return
    try:
        art_id = int(m.text.split()[1])
        d = load()
        for a in d["articoli"]:
            if a["id"] == art_id:
                a["boost"] = False
        save(d)
        bot.send_message(m.chat.id, f"Boost tolto per articolo {art_id}")
    except:
        bot.send_message(m.chat.id, "Uso: /togliBoost ID_ARTICOLO")

@bot.message_handler(commands=['attivaboostshop'])
def attiva_boost_shop(m):
    if m.from_user.id != ADMIN_ID:
        return
    try:
        user_id = int(m.text.split()[1])
        d = load()
        for s in d["shops"]:
            if s["user"] == user_id:
                s["boost_shop"] = True
        save(d)
        bot.send_message(m.chat.id, f"✅ Boost Shop 30 giorni attivato per {user_id}")
    except:
        bot.send_message(m.chat.id, "Uso: /attivaboostshop ID_UTENTE")

print("SHOP CLUB ITA online...")
bot.polling()

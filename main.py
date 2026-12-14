import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
from threading import Thread

TOKEN = "9129410193:AAG_58zvatQlJWowqrfy4lCGZILQ8b93-Ok"
FONDATORE_ID = 8555295746
FONDATORE_USERNAME = "@RexonResell"

bot = telebot.TeleBot(TOKEN)
boosts = {}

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

def is_fondatore(user_id):
    return user_id == FONDATORE_ID

def menu_principale():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🛍️ SHOP", callback_data="shop"), InlineKeyboardButton("📢 ANNUNCI", callback_data="annunci"))
    markup.row(InlineKeyboardButton("⚡ BOOST", callback_data="boost"))
    markup.row(InlineKeyboardButton("📩 ASSISTENZA @RexonResell", url="https://t.me/RexonResell"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    user = message.from_user
    testo = f"👋 Ciao {user.first_name}, benvenuto in *SHOP CLUB ITA* 🇮🇹\n\n🛍️ Il club #1 in Italia per Streetwear, Sneakers & Vintage\n⚡ Boost | 📢 Drop\n\n👤 Il tuo ID: `{user.id}`\n⚡ I tuoi Boost: {boosts.get(user.id, 0)}\n\n👑 Fondatore: {FONDATORE_USERNAME}\n📩 Assistenza sempre lui: {FONDATORE_USERNAME}"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown", reply_markup=menu_principale())

@bot.message_handler(commands=['help'])
def help_cmd(message):
    testo = "📋 *COMANDI SHOP CLUB ITA*\n\n🛍️ /shop - Negozio\n🔥 /drop - Ultimi drop\n🔎 /cerca <nome> - Cerca prodotto\n\n⚡ *BOOST SOLO @RexonResell*\n/addboost <id> <qta> - Dai boost\n/remboost <id> <qta> - Togli boost\n/myboost - Vedi i tuoi boost\n\n📢 /annuncio <testo> - Solo @RexonResell\n📢 /annunci - Vedi annunci\nℹ️ /info - Info\n📩 /supporto - Assistenza @RexonResell"
    bot.send_message(message.chat.id, testo, parse_mode="Markdown")

@bot.message_handler(commands=['shop'])
def shop(message):
    bot.send_message(message.chat.id, f"🛍️ *SHOP CLUB ITA*\n\n• Nike Dunk Low - €89\n• Carhartt Jacket - €120\n• Stussy Hoodie - €75\n• New Balance 550 - €95\n\n📩 Per comprare scrivi a {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['drop'])
def drop(message):
    bot.send_message(message.chat.id, f"🔥 *ULTIMO DROP*\n\n• Jordan 4 Retro - €140\n• Nike Air Force 1 - €70\n• Vintage Levi's 501 - €45\n\n👑 {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['cerca'])
def cerca(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Scrivi così: /cerca nike")
        return
    q = parts[1]
    bot.send_message(message.chat.id, f"🔎 Cerco *{q}*...\n\nSe non lo trovi scrivi a {FONDATORE_USERNAME}", parse_mode="Markdown")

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
    bot.send_message(message.chat.id, f"⚡ Hai *{boosts.get(uid, 0)}* Boost\nPer averne altri scrivi a {FONDATORE_USERNAME}", parse_mode="Markdown")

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
    bot.send_message(message.chat.id, f"📢 *ULTIMI ANNUNCI*\n\n1. 🔥 Drop settimanale attivo\n2. ⚡ Boost da {FONDATORE_USERNAME}\n\n📩 Assistenza: {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['info'])
def info(message):
    bot.send_message(message.chat.id, f"🇮🇹 *SHOP CLUB ITA*\n\n👑 Fondatore: {FONDATORE_USERNAME} (ID: {FONDATORE_ID})\n⚡ Boost solo da {FONDATORE_USERNAME}\n📩 Assistenza sempre {FONDATORE_USERNAME}", parse_mode="Markdown")

@bot.message_handler(commands=['supporto'])
def supporto(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📩 SCRIVI A @RexonResell", url="https://t.me/RexonResell"))
    bot.send_message(message.chat.id, f"📩 *ASSISTENZA*\n\n👑 Solo {FONDATORE_USERNAME} ti risponde\n🔗 https://t.me/RexonResell", parse_mode="Markdown", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def bottoni(call):
    if call.data == "shop":
        bot.send_message(call.message.chat.id, f"🛍️ Shop attivo!\nUsa /shop per vedere i prodotti")
    elif call.data == "annunci":
        bot.send_message(call.message.chat.id, f"📢 Nuovi drop attivi!\nAssistenza: {FONDATORE_USERNAME}")
    elif call.data == "boost":
        bot.send_message(call.message.chat.id, f"⚡ I Boost li dà SOLO {FONDATORE_USERNAME}.\nScrivi /myboost")
    bot.answer_callback_query(call.id)

if __name__ == "__main__":
    keep_alive()
    print("Bot Shop Club Ita avviato - @RexonResell")
    bot.infinity_polling()

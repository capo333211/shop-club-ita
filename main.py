import os
import logging
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler

# ============ CONFIG ============
TOKEN = "9129410193:AAG_58zvatQlJWowqrfy4lCGZILQ8b93-Ok"
FONDATORE_ID = 8555295746
FONDATORE_USERNAME = "@RexonResell"
VINTED_LINK = "https://www.vinted.it/member/IL_TUO_NOME_VINTED"  # <-- METTI QUI IL TUO LINK VINTED VERO

logging.basicConfig(level=logging.INFO)

# ============ SERVER PER UPTIMEROBOT ============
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

# ============ UTILS ============
boosts = {}

def is_fondatore(user_id):
    return user_id == FONDATORE_ID

def menu_principale():
    keyboard = [
        [InlineKeyboardButton("🛍️ SHOP", callback_data="shop"), InlineKeyboardButton("👕 VINTED", url=VINTED_LINK)],
        [InlineKeyboardButton("📢 ANNUNCI", callback_data="annunci"), InlineKeyboardButton("⚡ BOOST", callback_data="boost")],
        [InlineKeyboardButton("📩 ASSISTENZA @RexonResell", url="https://t.me/RexonResell")],
    ]
    return InlineKeyboardMarkup(keyboard)

# ============ COMANDI BASE ============
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    testo = (
        f"👋 Ciao {user.first_name}, benvenuto in **SHOP CLUB ITA** 🇮🇹\n\n"
        f"🛍️ Il club #1 in Italia per Streetwear, Sneakers & Vintage\n"
        f"👕 Vinted Ufficiale | ⚡ Boost | 📢 Drop\n\n"
        f"👤 Il tuo ID: `{user.id}`\n"
        f"⚡ I tuoi Boost: {boosts.get(user.id, 0)}\n\n"
        f"👑 Fondatore: {FONDATORE_USERNAME}\n"
        f"📩 Assistenza sempre lui: {FONDATORE_USERNAME}\n\n"
        f"Scegli dal menu qui sotto 👇"
    )
    await update.message.reply_text(testo, parse_mode="Markdown", reply_markup=menu_principale())

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    testo = (
        "📋 **COMANDI SHOP CLUB ITA**\n\n"
        "🛍️ **SHOP**\n"
        "/shop - Negozio\n"
        "/vinted - Link Vinted ufficiale\n"
        "/drop - Ultimi drop\n"
        "/cerca <nome> - Cerca un prodotto\n\n"
        "⚡ **BOOST - SOLO @RexonResell**\n"
        "/addboost <id> <quantità> - Solo @RexonResell dà boost\n"
        "/remboost <id> <quantità> - Solo @RexonResell toglie boost\n"
        "/myboost - Vedi i tuoi boost\n\n"
        "📢 **ANNUNCI**\n"
        "/annuncio <testo> - Solo @RexonResell\n"
        "/annunci - Vedi ultimi annunci\n\n"
        "ℹ️ /info - Info club\n"
        "📩 /supporto - Assistenza @RexonResell"
    )
    await update.message.reply_text(testo, parse_mode="Markdown")

async def shop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    testo = (
        "🛍️ **SHOP CLUB ITA - NEGOZIO**\n\n"
        "🔥 **IN EVIDENZA OGGI:**\n"
        "• Nike Dunk Low - €89\n"
        "• Carhartt Jacket - €120\n"
        "• Stussy Hoodie - €75\n"
        "• New Balance 550 - €95\n\n"
        f"👕 Vedi tutto su Vinted 👉 {VINTED_LINK}\n\n"
        f"📩 Per comprare scrivi a {FONDATORE_USERNAME}"
    )
    await update.message.reply_text(testo, parse_mode="Markdown")

async def vinted(update: Update, context: ContextTypes.DEFAULT_TYPE):
    testo = (
        "👕 **VINTED UFFICIALE SHOP CLUB ITA**\n\n"
        f"🔗 {VINTED_LINK}\n\n"
        "✅ Spedizione veloce\n"
        "✅ Prodotti verificati\n"
        "✅ Nuovi drop ogni giorno\n\n"
        f"👑 Gestito da {FONDATORE_USERNAME}\n"
        "Seguici e attiva le notifiche! 🔔"
    )
    keyboard = [[InlineKeyboardButton("👕 APRI VINTED", url=VINTED_LINK)]]
    await update.message.reply_text(testo, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def drop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    testo = (
        "🔥 **ULTIMO DROP**\n\n"
        "• Jordan 4 Retro - €140\n"
        "• Nike Air Force 1 White - €70\n"
        "• Vintage Levi's 501 - €45\n\n"
        f"👕 Compra su Vinted 👉 {VINTED_LINK}\n"
        f"👑 {FONDATORE_USERNAME}"
    )
    await update.message.reply_text(testo, parse_mode="Markdown")

async def cerca(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Scrivi così: /cerca nike")
        return
    q = " ".join(context.args)
    await update.message.reply_text(f"🔎 Sto cercando **{q}**...\n\nTrovato su Vinted 👉 {VINTED_LINK}\n\nSe non lo trovi scrivi a {FONDATORE_USERNAME} e te lo procura!", parse_mode="Markdown")

# ============ BOOST - SOLO @RexonResell ============
async def addboost(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_fondatore(update.effective_user.id):
        await update.message.reply_text(f"⛔ Non hai i permessi. Solo {FONDATORE_USERNAME} può mettere i boost.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /addboost <id_utente> <quantità>\nEsempio: /addboost 123456 10")
        return
    try:
        target = int(context.args[0])
        qty = int(context.args[1])
    except:
        await update.message.reply_text("ID e quantità devono essere numeri.")
        return
    boosts[target] = boosts.get(target, 0) + qty
    await update.message.reply_text(f"✅ {FONDATORE_USERNAME} ha aggiunto {qty} ⚡ Boost a `{target}`\nTotale ora: {boosts[target]} ⚡", parse_mode="Markdown")

async def remboost(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_fondatore(update.effective_user.id):
        await update.message.reply_text(f"⛔ Solo {FONDATORE_USERNAME} può togliere i boost.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /remboost <id> <quantità>")
        return
    target = int(context.args[0]); qty = int(context.args[1])
    boosts[target] = max(0, boosts.get(target, 0) - qty)
    await update.message.reply_text(f"➖ Tolti {qty} Boost a {target}. Totale: {boosts[target]}")

async def myboost(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"⚡ Hai **{boosts.get(uid, 0)}** Boost\n\nPer averne altri scrivi a {FONDATORE_USERNAME}", parse_mode="Markdown")

# ============ ANNUNCI ============
async def annuncio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_fondatore(update.effective_user.id):
        await update.message.reply_text(f"⛔ Solo {FONDATORE_USERNAME} può fare annunci.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /annuncio <testo>\nEsempio: /annuncio Nuovo drop Jordan!")
        return
    testo_annuncio = " ".join(context.args)
    testo = (
        f"📢 **ANNUNCIO UFFICIALE - SHOP CLUB ITA** 📢\n\n"
        f"{testo_annuncio}\n\n"
        f"🛍️ Compra ora su Vinted 👉 {VINTED_LINK}\n"
        f"⚡ Boost solo da {FONDATORE_USERNAME}\n"
        f"📩 Assistenza: {FONDATORE_USERNAME}\n\n"
        f"#ShopClubIta #Vinted #Streetwear"
    )
    await update.message.reply_text(testo, parse_mode="Markdown")

async def annunci(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📢 **ULTIMI ANNUNCI**\n\n"
        f"1. 🔥 Drop settimanale attivo su Vinted\n"
        f"2. ⚡ Boost disponibili - chiedi a {FONDATORE_USERNAME}\n\n"
        f"👕 Vinted: {VINTED_LINK}\n"
        f"📩 Assistenza: {FONDATORE_USERNAME}"
    )

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🇮🇹 **SHOP CLUB ITA**\n\n"
        "Il club italiano per chi ama Streetwear, Sneakers e Vintage.\n\n"
        f"👕 Vinted: {VINTED_LINK}\n"
        f"👑 Fondatore: {FONDATORE_USERNAME} (ID: {FONDATORE_ID})\n"
        f"⚡ Boost solo da {FONDATORE_USERNAME}\n"
        f"📩 Assistenza sempre {FONDATORE_USERNAME}\n"
        "📢 Drop ogni giorno\n\n"
        "Usa /help per tutti i comandi."
    )

async def supporto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    testo = (
        f"📩 **ASSISTENZA SHOP CLUB ITA**\n\n"
        f"👑 Solo {FONDATORE_USERNAME} ti risponde\n"
        f"🔗 Clicca qui: https://t.me/RexonResell\n\n"
        f"Scrivi per:\n"
        f"• Ordini\n"
        f"• Boost ⚡\n"
        f"• Info Vinted\n"
        f"• Problemi\n\n"
        f"Risponde entro 24h."
    )
    keyboard = [[InlineKeyboardButton("📩 SCRIVI A @RexonResell", url="https://t.me/RexonResell")]]
    await update.message.reply_text(testo, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

# ============ BOTTONI ============
async def bottoni(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data == "shop":
        await query.message.reply_text(f"🛍️ Shop attivo!\nVinted: {VINTED_LINK}\nUsa /shop per vedere i prodotti")
    elif data == "annunci":
        await query.message.reply_text(f"📢 Annunci:\nNuovi drop su Vinted 👉 {VINTED_LINK}\nAssistenza: {FONDATORE_USERNAME}")
    elif data == "boost":
        await query.message.reply_text(f"⚡ I Boost li dà SOLO {FONDATORE_USERNAME}.\nScrivi /myboost per vedere i tuoi\nScrivi /supporto per richiederli")

# ============ AVVIO ============
def main():
    keep_alive()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("shop", shop))
    app.add_handler(CommandHandler("vinted", vinted))
    app.add_handler(CommandHandler("drop", drop))
    app.add_handler(CommandHandler("cerca", cerca))
    app.add_handler(CommandHandler("addboost", addboost))
    app.add_handler(CommandHandler("remboost", remboost))
    app.add_handler(CommandHandler("myboost", myboost))
    app.add_handler(CommandHandler("annuncio", annuncio))
    app.add_handler(CommandHandler("annunci", annunci))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(CommandHandler("supporto", supporto))
    app.add_handler(CallbackQueryHandler(bottoni))
    print("Bot Shop Club Ita avviato - Fondatore @RexonResell - UptimeRobot OK")
    app.run_polling()

if __name__ == "__main__":
    main()

import logging
import os
import json
from datetime import datetime
from io import BytesIO

import qrcode
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
    CallbackQueryHandler,
    ConversationHandler,
)

# --- CONFIG ---
BOT_TOKEN = "8139710515:AAFrQntEDhctg5YKDGQ6fIL6y4U6b-uCfww"
ADMIN_CHAT_ID = 7889655289  # Replace with your Telegram user ID
DATA_FILE = "data.json"
LOG_FILE = "messages.log"

# --- LOGGING ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# --- DATA HANDLING ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"products": [], "faqs": [], "wallet_address": "", "users": []}
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


# --- HELPERS ---
def log_message(user, text):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now()}] {user}: {text}\n")


def is_admin(user_id):
    return user_id == ADMIN_CHAT_ID


# --- USER REGISTRATION ---
def register_user(user_id):
    data = load_data()
    if user_id not in data["users"]:
        data["users"].append(user_id)
        save_data(data)


# --- MAIN MENU ---
async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update.effective_user.id)
    keyboard = [
        [InlineKeyboardButton("🛍️ View Products", callback_data="view_products_0")],
        [InlineKeyboardButton("💳 Make a Payment", callback_data="payment")],
        [InlineKeyboardButton("❓ FAQs", callback_data="faqs")],
        [InlineKeyboardButton("💬 General Inquiry", callback_data="inquiry")],
    ]
    if is_admin(update.effective_user.id):
        keyboard.append([InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 *Welcome to Dynamic Services!*\n\nHow can I help you today?",
        reply_markup=reply_markup,
        parse_mode="Markdown",
    )


# --- HANDLERS ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_main_menu(update, context)


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = load_data()

    if query.data.startswith("view_products_"):
        page = int(query.data.split("_")[2])
        await show_products(query.message, context, page)
    elif query.data == "payment":
        await handle_payment(query.message, context)
    elif query.data == "faqs":
        await show_faqs(query.message, context)
    elif query.data == "inquiry":
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text="Please describe your inquiry. Our support team will get back to you shortly.",
        )
    elif query.data == "admin_panel":
        await show_admin_panel(query.message, context)
    elif query.data.startswith("product_"):
        product_index = int(query.data.split("_")[1])
        await show_product_details(query.message, context, product_index)
    elif query.data.startswith("faq_"):
        faq_index = int(query.data.split("_")[1])
        await show_faq_answer(query.message, context, faq_index)
    elif query.data == "add_product":
        await add_product_start(query.message, context)
    elif query.data == "delete_product":
        await delete_product_start(query.message, context)
    elif query.data == "add_faq":
        await add_faq_start(query.message, context)
    elif query.data == "delete_faq":
        await delete_faq_start(query.message, context)
    elif query.data == "set_wallet":
        await set_wallet_start(query.message, context)
    elif query.data == "broadcast":
        await broadcast_start(query.message, context)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    log_message(user.username or user.id, text)

    await update.message.reply_text(
        "Thank you for your message! Our support team will get back to you soon."
    )
    await context.bot.send_message(
        chat_id=ADMIN_CHAT_ID, text=f"[User: {user.username or user.id}]\n{text}"
    )


# --- PRODUCT MANAGEMENT ---
async def show_products(message, context: ContextTypes.DEFAULT_TYPE, page=0):
    data = load_data()
    products = data["products"]
    if not products:
        await message.reply_text("There are no products available at the moment.")
        return

    product_index = page
    product = products[product_index]

    caption = f"*__{product['name']}__*\n\n{product['description']}\n\n*Price:* ${product['price']}"

    # Pagination buttons
    keyboard = []
    row = []
    if page > 0:
        row.append(InlineKeyboardButton("⬅️ Previous", callback_data=f"view_products_{page - 1}"))
    if page < len(products) - 1:
        row.append(InlineKeyboardButton("Next ➡️", callback_data=f"view_products_{page + 1}"))
    keyboard.append(row)

    reply_markup = InlineKeyboardMarkup(keyboard)

    if product["video_id"]:
        await message.reply_video(
            video=product["video_id"],
            caption=caption,
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )
    else:
        await message.reply_photo(
            photo=product["image_id"],
            caption=caption,
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )

async def show_product_details(message, context: ContextTypes.DEFAULT_TYPE, product_index):
    data = load_data()
    product = data["products"][product_index]
    caption = f"*__{product['name']}__*\n\n{product['description']}\n\n*Price:* ${product['price']}"

    if product["video_id"]:
        await message.reply_video(
            video=product["video_id"],
            caption=caption,
            parse_mode="Markdown",
        )
    else:
        await message.reply_photo(
            photo=product["image_id"],
            caption=caption,
            parse_mode="Markdown",
        )


# --- FAQ MANAGEMENT ---
async def show_faqs(message, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    faqs = data["faqs"]
    if not faqs:
        await message.reply_text("There are no FAQs available at the moment.")
        return

    keyboard = []
    for i, faq in enumerate(faqs):
        keyboard.append([InlineKeyboardButton(faq["question"], callback_data=f"faq_{i}")])

    await message.reply_text("*Frequently Asked Questions*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def show_faq_answer(message, context: ContextTypes.DEFAULT_TYPE, faq_index):
    data = load_data()
    faq = data["faqs"][faq_index]
    await message.reply_text(f"*Q: {faq['question']}*\n\nA: {faq['answer']}", parse_mode="Markdown")


# --- PAYMENT ---
async def handle_payment(message, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    wallet_address = data["wallet_address"]
    if not wallet_address:
        await message.reply_text("Payments are currently unavailable.")
        return

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(wallet_address)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, "PNG")
    buffer.seek(0)

    await message.reply_photo(
        photo=buffer,
        caption=f"Please send the payment to the following USDT BEP20 address:\n\n`{wallet_address}`\n\nAfter sending, please reply with the transaction hash (TxID).",
        parse_mode="Markdown",
    )


# --- ADMIN PANEL ---
async def show_admin_panel(message, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("➕ Add Product", callback_data="add_product")],
        [InlineKeyboardButton("➖ Delete Product", callback_data="delete_product")],
        [InlineKeyboardButton("➕ Add FAQ", callback_data="add_faq")],
        [InlineKeyboardButton("➖ Delete FAQ", callback_data="delete_faq")],
        [InlineKeyboardButton("✏️ Set Wallet Address", callback_data="set_wallet")],
        [InlineKeyboardButton("📢 Broadcast Message", callback_data="broadcast")],
    ]
    await message.reply_text("*Admin Panel*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


# --- ADMIN CONVERSATIONS ---
ADD_PRODUCT_NAME, ADD_PRODUCT_DESC, ADD_PRODUCT_PRICE, ADD_PRODUCT_MEDIA = range(4)
DELETE_PRODUCT = 0
ADD_FAQ_QUESTION, ADD_FAQ_ANSWER = range(2)
DELETE_FAQ = 0
SET_WALLET = 0
BROADCAST = 0

async def add_product_start(message, context: ContextTypes.DEFAULT_TYPE):
    await message.reply_text("Please enter the product name.")
    return ADD_PRODUCT_NAME

async def add_product_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["product_name"] = update.message.text
    await update.message.reply_text("Please enter the product description.")
    return ADD_PRODUCT_DESC

async def add_product_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["product_desc"] = update.message.text
    await update.message.reply_text("Please enter the product price (in USD).")
    return ADD_PRODUCT_PRICE

async def add_product_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["product_price"] = update.message.text
    await update.message.reply_text("Please upload an image or video for the product.")
    return ADD_PRODUCT_MEDIA

async def add_product_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    image_id = update.message.photo[-1].file_id if update.message.photo else None
    video_id = update.message.video.file_id if update.message.video else None

    new_product = {
        "name": context.user_data["product_name"],
        "description": context.user_data["product_desc"],
        "price": context.user_data["product_price"],
        "image_id": image_id,
        "video_id": video_id,
    }
    data["products"].append(new_product)
    save_data(data)

    await update.message.reply_text("Product added successfully!")
    return ConversationHandler.END

async def delete_product_start(message, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    products = data["products"]
    if not products:
        await message.reply_text("There are no products to delete.")
        return ConversationHandler.END

    keyboard = []
    for i, product in enumerate(products):
        keyboard.append([InlineKeyboardButton(product["name"], callback_data=f"del_product_{i}")])

    await message.reply_text("Select a product to delete:", reply_markup=InlineKeyboardMarkup(keyboard))
    return DELETE_PRODUCT

async def delete_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    product_index = int(query.data.split("_")[2])
    data = load_data()
    del data["products"][product_index]
    save_data(data)
    await query.message.reply_text("Product deleted successfully!")
    return ConversationHandler.END

async def add_faq_start(message, context: ContextTypes.DEFAULT_TYPE):
    await message.reply_text("Please enter the FAQ question.")
    return ADD_FAQ_QUESTION

async def add_faq_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["faq_question"] = update.message.text
    await update.message.reply_text("Please enter the FAQ answer.")
    return ADD_FAQ_ANSWER

async def add_faq_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    new_faq = {
        "question": context.user_data["faq_question"],
        "answer": update.message.text,
    }
    data["faqs"].append(new_faq)
    save_data(data)
    await update.message.reply_text("FAQ added successfully!")
    return ConversationHandler.END

async def delete_faq_start(message, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    faqs = data["faqs"]
    if not faqs:
        await message.reply_text("There are no FAQs to delete.")
        return ConversationHandler.END

    keyboard = []
    for i, faq in enumerate(faqs):
        keyboard.append([InlineKeyboardButton(faq["question"], callback_data=f"del_faq_{i}")])

    await message.reply_text("Select a FAQ to delete:", reply_markup=InlineKeyboardMarkup(keyboard))
    return DELETE_FAQ

async def delete_faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    faq_index = int(query.data.split("_")[2])
    data = load_data()
    del data["faqs"][faq_index]
    save_data(data)
    await query.message.reply_text("FAQ deleted successfully!")
    return ConversationHandler.END

async def set_wallet_start(message, context: ContextTypes.DEFAULT_TYPE):
    await message.reply_text("Please enter the new USDT BEP20 wallet address.")
    return SET_WALLET

async def set_wallet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    data["wallet_address"] = update.message.text
    save_data(data)
    await update.message.reply_text("Wallet address updated successfully!")
    return ConversationHandler.END

async def broadcast_start(message, context: ContextTypes.DEFAULT_TYPE):
    await message.reply_text("Please enter the message to broadcast to all users.")
    return BROADCAST

async def broadcast_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    for user_id in data["users"]:
        try:
            await context.bot.send_message(chat_id=user_id, text=update.message.text)
        except Exception as e:
            logging.error(f"Failed to send message to {user_id}: {e}")
    await update.message.reply_text("Broadcast sent successfully!")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Operation cancelled.")
    return ConversationHandler.END


# --- MAIN ---
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    add_product_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(add_product_start, pattern="^add_product$")],
        states={
            ADD_PRODUCT_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_product_name)],
            ADD_PRODUCT_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_product_desc)],
            ADD_PRODUCT_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_product_price)],
            ADD_PRODUCT_MEDIA: [MessageHandler(filters.PHOTO | filters.VIDEO, add_product_media)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    delete_product_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(delete_product_start, pattern="^delete_product$")],
        states={
            DELETE_PRODUCT: [CallbackQueryHandler(delete_product, pattern="^del_product_")]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    add_faq_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(add_faq_start, pattern="^add_faq$")],
        states={
            ADD_FAQ_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_faq_question)],
            ADD_FAQ_ANSWER: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_faq_answer)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    delete_faq_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(delete_faq_start, pattern="^delete_faq$")],
        states={
            DELETE_FAQ: [CallbackQueryHandler(delete_faq, pattern="^del_faq_")]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    set_wallet_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(set_wallet_start, pattern="^set_wallet$")],
        states={
            SET_WALLET: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_wallet)]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    broadcast_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(broadcast_start, pattern="^broadcast$")],
        states={
            BROADCAST: [MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast_message)]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callback_query))
    app.add_handler(add_product_handler)
    app.add_handler(delete_product_handler)
    app.add_handler(add_faq_handler)
    app.add_handler(delete_faq_handler)
    app.add_handler(set_wallet_handler)
    app.add_handler(broadcast_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
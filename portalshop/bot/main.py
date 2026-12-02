"""VORTEX Telegram bot starter.

Configure TELEGRAM_BOT_TOKEN in the process environment.
This starter intentionally does not accept payments or request login codes.
"""
import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
log = logging.getLogger("vortex.bot")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
WEBAPP_URL = os.getenv("PORTALSHOP_WEBAPP_URL", "https://snipermod.ir/portalshop/").strip()
SUPPORT_USERNAME = os.getenv("PORTALSHOP_SUPPORT_USERNAME", "PIXORA1support").strip().lstrip("@")
OWNER_TELEGRAM_ID = int(os.getenv("PORTALSHOP_OWNER_ID", "8928632411") or "0")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [
        [InlineKeyboardButton("🛍 ورود به فروشگاه", web_app=WebAppInfo(url=WEBAPP_URL))],
        [
            InlineKeyboardButton("⭐ ستاره تلگرام", callback_data="catalog:stars"),
            InlineKeyboardButton("🚀 پرمیوم", callback_data="catalog:premium"),
        ],
        [
            InlineKeyboardButton("💎 TON", callback_data="catalog:ton"),
            InlineKeyboardButton("🎁 گیفت", callback_data="catalog:gifts"),
        ],
        [InlineKeyboardButton("💠 NFT و یوزرنیم", callback_data="catalog:nft")],
    ]
    if SUPPORT_USERNAME:
        keyboard.append([InlineKeyboardButton("💬 پشتیبانی", url=f"https://t.me/{SUPPORT_USERNAME}")])
    text = (
        "سلام! به VORTEX خوش اومدی 👋\n\n"
        "بازار محصولات تلگرام و دارایی‌های دیجیتال.\n"
        "برای مشاهده محصولات، فروشگاه رو باز کن."
    )
    await update.effective_message.reply_text(
        text, reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    labels = {
        'stars': '⭐ ستاره تلگرام',
        'ton': '💎 TON',
        'premium': '🚀 تلگرام پرمیوم',
        'gifts': '🎁 گیفت تلگرام',
        'nft': '💠 NFT و یوزرنیم',
    }
    key = query.data.split(':', 1)[-1]
    await query.message.reply_text(
        f"بخش {labels.get(key, 'محصولات')} انتخاب شد. برای مشاهده موجودی و قیمت واقعی، فروشگاه را باز کن.",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton('🛍 ورود به فروشگاه', web_app=WebAppInfo(url=WEBAPP_URL))]])
    )


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not OWNER_TELEGRAM_ID or user.id != OWNER_TELEGRAM_ID:
        await update.effective_message.reply_text("⛔ دسترسی مجاز نیست.")
        return
    await update.effective_message.reply_text(
        "پنل مدیریتی VORTEX هنوز به API امن متصل نشده است.\n"
        f"Bot: configured\nWeb App: {WEBAPP_URL}\nSupport: {SUPPORT_USERNAME or 'تنظیم نشده'}"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "برای شروع /start رو بزن. برای خرید و پشتیبانی فقط از مسیرهای رسمی فروشگاه استفاده کن."
    )


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing; configure it as an environment variable.")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(CallbackQueryHandler(category_callback, pattern=r"^catalog:(stars|ton|premium|gifts|nft)$"))
    log.info("VORTEX bot starting in polling mode")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
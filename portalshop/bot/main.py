"""VORTEX Telegram storefront bot.

Secrets are read only from environment variables. No payment is accepted here yet.
"""
import asyncio
import html
import json
import logging
import os
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
log = logging.getLogger("vortex.bot")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
WEBAPP_URL = os.getenv("PORTALSHOP_WEBAPP_URL", "https://snipermod.ir/").strip()
API_URL = os.getenv("PORTALSHOP_API_URL", "https://snipermod.ir/portalshop/api").rstrip("/")
SUPPORT_USERNAME = os.getenv("PORTALSHOP_SUPPORT_USERNAME", "PIXORA1support").strip().lstrip("@")
OWNER_TELEGRAM_ID = int(os.getenv("PORTALSHOP_OWNER_ID", "8928632411") or "0")

CATEGORY_LABELS = {
    "stars": "⭐ ستاره تلگرام",
    "ton": "💎 TON",
    "premium": "🚀 تلگرام پرمیوم",
    "gifts": "🎁 گیفت تلگرام",
    "nft": "💠 NFT و یوزرنیم",
}


def fetch_catalog() -> list[dict]:
    request = Request(
        f"{API_URL}/catalog",
        headers={"Accept": "application/json", "User-Agent": "VORTEX-Telegram-Bot/1.0"},
    )
    with urlopen(request, timeout=8) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not payload.get("ok") or not isinstance(payload.get("products"), list):
        raise ValueError("Invalid catalog response")
    return payload["products"]


async def get_catalog() -> list[dict]:
    return await asyncio.to_thread(fetch_catalog)


def store_keyboard() -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton("🛍 ورود به فروشگاه", web_app=WebAppInfo(url=WEBAPP_URL))]]
    rows.extend([
        [
            InlineKeyboardButton("⭐ ستاره", callback_data="catalog:stars"),
            InlineKeyboardButton("🚀 پرمیوم", callback_data="catalog:premium"),
        ],
        [
            InlineKeyboardButton("💎 TON", callback_data="catalog:ton"),
            InlineKeyboardButton("🎁 گیفت", callback_data="catalog:gifts"),
        ],
        [InlineKeyboardButton("💠 NFT و یوزرنیم", callback_data="catalog:nft")],
        [InlineKeyboardButton("📦 مشاهده کاتالوگ", callback_data="catalog:all")],
    ])
    if SUPPORT_USERNAME:
        rows.append([InlineKeyboardButton("💬 پشتیبانی", url=f"https://t.me/{SUPPORT_USERNAME}")])
    return InlineKeyboardMarkup(rows)


def product_line(product: dict) -> str:
    title = html.escape(str(product.get("title") or "محصول"))
    description = html.escape(str(product.get("description") or ""))
    price = product.get("price_amount")
    currency = html.escape(str(product.get("price_currency") or ""))
    if price is None:
        price_text = "قیمت: استعلام از پشتیبانی"
    else:
        price_text = f"قیمت ثبت‌شده: {html.escape(str(price))} {currency}".strip()
    return f"• <b>{title}</b>\n  {description}\n  {price_text}"


async def show_catalog(message, category: str = "all") -> None:
    try:
        products = await get_catalog()
        if category != "all":
            products = [p for p in products if p.get("category") == category]
        if not products:
            await message.reply_text(
                "فعلاً محصول فعالی در این بخش ثبت نشده است. برای استعلام با پشتیبانی تماس بگیر.",
                reply_markup=store_keyboard(),
            )
            return
        heading = "📦 کاتالوگ VORTEX" if category == "all" else CATEGORY_LABELS.get(category, "محصولات")
        lines = [heading, ""]
        lines.extend(product_line(p) for p in products[:15])
        lines += ["", "برای ثبت سفارش، فعلاً از پشتیبانی راهنمایی بگیر؛ پرداخت خودکار هنوز فعال نیست."]
        await message.reply_text(
            "\n\n".join(lines),
            parse_mode="HTML",
            reply_markup=store_keyboard(),
            disable_web_page_preview=True,
        )
    except (HTTPError, URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        log.warning("Catalog unavailable: %s", exc)
        await message.reply_text(
            "در حال حاضر دریافت کاتالوگ ممکن نیست. لطفاً کمی بعد دوباره تلاش کن یا با پشتیبانی تماس بگیر.",
            reply_markup=store_keyboard(),
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "سلام! به VORTEX خوش اومدی 👋\n\n"
        "بازار محصولات تلگرام و دارایی‌های دیجیتال.\n"
        "برای مشاهده محصولات، فروشگاه یا کاتالوگ را باز کن.",
        reply_markup=store_keyboard(),
    )


async def catalog_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await show_catalog(update.effective_message)


async def category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    category = query.data.split(":", 1)[-1]
    await show_catalog(query.message, category)


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not OWNER_TELEGRAM_ID or user.id != OWNER_TELEGRAM_ID:
        await update.effective_message.reply_text("⛔ دسترسی مجاز نیست.")
        return
    try:
        products = await get_catalog()
        api_status = f"متصل · {len(products)} محصول"
    except Exception as exc:
        log.warning("Admin catalog check failed: %s", exc)
        api_status = "در دسترس نیست"
    await update.effective_message.reply_text(
        "👑 پنل وضعیت VORTEX\n"
        f"API: {api_status}\n"
        f"Web App: {WEBAPP_URL}\n"
        f"Support: @{SUPPORT_USERNAME if SUPPORT_USERNAME else 'تنظیم نشده'}\n\n"
        "ثبت سفارش و پرداخت خودکار هنوز فعال نشده است."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "/start - شروع\n/catalog - مشاهده کاتالوگ\n/admin - وضعیت مدیریتی"
    )


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing; configure it as a private environment variable.")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("catalog", catalog_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(CallbackQueryHandler(category_callback, pattern=r"^catalog:(all|stars|ton|premium|gifts|nft)$"))
    log.info("VORTEX bot starting in polling mode")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

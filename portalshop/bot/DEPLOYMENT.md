# PortalShop bot deployment

## Requirements
- Python 3.10+
- Install dependencies: `python -m pip install -r requirements.txt`
- A continuously running Python process or worker. Many shared cPanel plans terminate long-running processes; confirm Python app/worker support with the host. If unavailable, use a small managed VPS/worker rather than relying on cron polling.

## Environment
Set these variables in the hosting environment:
- `TELEGRAM_BOT_TOKEN`: token from BotFather (secret; never commit it).
- `PORTALSHOP_WEBAPP_URL`: HTTPS URL of the deployed Mini App/storefront.
- `PORTALSHOP_SUPPORT_USERNAME`: support account username without @ (optional).
- `PORTALSHOP_OWNER_ID`: numeric Telegram user ID for the owner-only /admin status command.
- `LOG_LEVEL`: INFO in production.

## Run
```bash
python -m pip install -r requirements.txt
python main.py
```

The current bot uses long polling. Run only one instance per bot token. Do not configure a webhook at the same time.

## Current functionality
- /start menu with catalog categories and Mini App launch.
- Category callbacks route users to the storefront.
- /help and owner-only /admin status command.
- No live checkout, balance, withdrawal, product delivery, or admin mutations are enabled yet.

## Before accepting orders
- Configure a real support username and owner Telegram ID.
- Deploy the API and database migrations.
- Validate Telegram Mini App initData server-side.
- Implement Telegram Stars invoice/pre-checkout/successful-payment handling for digital goods sold in Telegram.
- Persist Telegram charge IDs and process updates idempotently.
- Add a tested fulfillment/refund/support workflow.
- Never ask customers for Telegram passwords, login codes, seed phrases, or private keys.
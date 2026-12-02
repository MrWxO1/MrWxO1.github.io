# VORTEX

A premium Persian RTL Telegram digital-assets storefront prototype with a luxury black-and-gold identity for Telegram Stars, TON, Telegram Premium, Telegram Gifts, NFTs and collectible usernames.

## Current status

- `index.html`: responsive storefront UI prototype with category filtering, search and favorites.
- No real checkout, user accounts, live prices, order fulfillment, or wallet operations are implemented yet.
- All displayed catalog labels are illustrative; no live inventory or pricing is claimed.

## Proposed production architecture

- Telegram bot: Python (python-telegram-bot or aiogram).
- Telegram Mini App and standalone web storefront: responsive frontend served over HTTPS.
- Backend: PHP 8.2+ REST API suitable for cPanel hosting.
- Database: MySQL 8 / MariaDB supported by the host.
- Admin: role-based web panel with audit logs.
- Deployment: static frontend and PHP API on the cPanel host; bot worker only if the host supports persistent processes, otherwise a small managed worker/VPS.

## Payment policy — important

1. Digital goods and services sold inside a Telegram bot or Mini App must use Telegram Stars (currency `XTR`) under Telegram's current Bot Platform rules. Implement invoices, pre-checkout validation, successful-payment confirmation, charge-ID persistence and refunds/support.
2. Do not present card transfer or external crypto checkout as an alternative payment method inside the bot/Mini App for digital goods.
3. For the standalone website, card-transfer and TON payment flows must be separately reviewed against applicable law, payment-provider terms, and Telegram rules before activation.
4. Any cryptocurrency wallet connection inside a Mini App must use TON Connect. Never request seed phrases or private keys.
5. The internal wallet must be an auditable double-entry/immutable ledger, not a mutable balance field. Do not accept deposits or allow withdrawals until legal, custody, KYC/AML, and payment-provider requirements are assessed.

Official references:
- https://core.telegram.org/bots/payments-stars
- https://telegram.org/tos/bot-developers
- https://core.telegram.org/bots/features

## Security requirements

- Keep bot tokens, database credentials, API secrets and TON signing keys out of Git.
- Use environment variables or cPanel secrets/config outside the public web root.
- Verify Telegram webhook secret tokens and Mini App initData on the backend; never trust client-provided user IDs or prices.
- Use prepared SQL statements, CSRF protection for browser sessions, rate limits, strict admin roles and HTTPS.
- Make order/payment processing idempotent; store Telegram charge IDs and blockchain transaction hashes with unique constraints.
- Record immutable wallet ledger entries and admin audit events.
- Back up the database and test restore procedures.

## Suggested build sequence

1. Confirm hosting capabilities and create production configuration outside the public directory.
2. Create schema and migrations for users, products, orders, payments, wallet ledger and audit logs.
3. Implement authenticated Telegram webhook and verified Mini App session.
4. Implement Stars invoice lifecycle and delivery/refund/support paths.
5. Implement independent website checkout after compliance and provider review.
6. Implement TON Connect and on-chain transaction verification.
7. Add admin dashboard, tests, monitoring and backup automation.

## Deploying the current preview

Upload `index.html` to a web directory (for example `public_html/portalshop/`) or use GitHub Pages preview. It is only a frontend prototype; do not use it to collect real payments or customer secrets.
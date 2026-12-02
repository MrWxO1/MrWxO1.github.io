# راهنمای نصب VORTEX روی cPanel

این راهنما برای هاست اشتراکی cPanel و دامنه `snipermod.ir` نوشته شده است. این مرحله فقط API خواندنی و دیتابیس پایه را آماده می‌کند؛ پرداخت، کیف پول و تحویل خودکار هنوز فعال نیستند.

## ۱) ساختار فایل‌ها

فایل‌های داخل پوشه `portalshop` مخزن را در این مسیر قرار دهید. برای نمایش فروشگاه روی دامنه اصلی، فایل `portalshop/index.html` را به‌عنوان `public_html/index.html` کپی کنید:

```text
public_html/
├── index.html                 # صفحه اصلی VORTEX (در حال حاضر)
└── portalshop/
    └── api/
        ├── .htaccess
        ├── bootstrap.php
        ├── config.example.php
        └── index.php
```

پوشه‌های `database` و `bot` نباید به‌عنوان مسیر عمومی قابل مرور باشند. فایل SQL را فقط از طریق phpMyAdmin وارد کنید. کد ربات را فقط در محیط اجرای خصوصی قرار دهید.

## ۲) ساخت دیتابیس

در cPanel وارد **MySQL Database Wizard** شوید:
1. یک دیتابیس جدید بسازید.
2. یک کاربر دیتابیس با رمز قوی بسازید.
3. کاربر را به دیتابیس وصل کنید و دسترسی‌های لازم (برای نصب اولیه ALL PRIVILEGES) را بدهید.
4. نام کامل دیتابیس، نام کامل کاربر و رمز را در جای امن نگه دارید.

سپس از **phpMyAdmin** دیتابیس جدید را انتخاب کنید و ابتدا `database/schema.sql` و بعد `database/seed.sql` را Import کنید.

## ۳) تنظیم محرمانه اتصال

در File Manager یک پوشه خارج از `public_html` بسازید، کنار آن نه داخل آن:

```text
/home/CPANEL_USER/vortex-private/config.php
```

محتوای فایل:

```php
<?php
declare(strict_types=1);
return [
    'app_env' => 'production',
    'app_url' => 'https://snipermod.ir',
    'db' => [
        'host' => 'localhost',
        'port' => 3306,
        'name' => 'CPANEL_DATABASE_NAME',
        'user' => 'CPANEL_DATABASE_USER',
        'password' => 'PUT_A_LONG_RANDOM_PASSWORD_HERE',
        'charset' => 'utf8mb4',
    ],
    'telegram' => [
        'bot_token' => '',
        'webhook_secret' => '',
    ],
];
```

مقادیر نمونه را با اطلاعات واقعی cPanel جایگزین کنید. این فایل را داخل GitHub یا `public_html` نگذارید. توکن ربات را در چت نفرستید.

API به‌صورت پیش‌فرض همین مسیر خصوصی را پیدا می‌کند. در صورت تغییر مسیر، متغیر محیطی `PORTALSHOP_CONFIG` را روی مسیر کامل فایل تنظیم کنید.

## ۴) تست API

بعد از آپلود پوشه API، این آدرس را باز کنید:

`https://snipermod.ir/portalshop/api/health`

پاسخ موفق باید JSON با `ok: true` و `database: connected` داشته باشد. اگر `not_ready` دیدید، فایل تنظیمات یا دسترسی دیتابیس هنوز درست نیست. خطاهای داخلی عمداً به بازدیدکننده نمایش داده نمی‌شوند.

## ۵) ربات تلگرام

ربات فعلی با long polling اجرا می‌شود و به یک پردازش Python همیشه‌روشن نیاز دارد. قبل از تنظیم، از پشتیبانی هاست بپرسید آیا **Persistent Python Process / Background Worker** روی پلن شما مجاز است یا خیر. اگر نیست، ربات را روی worker/VPS جدا اجرا کنید؛ توکن را فقط در متغیر محیطی خصوصی قرار دهید.

متغیرهای موردنیاز:
- `TELEGRAM_BOT_TOKEN` (محرمانه)
- `PORTALSHOP_WEBAPP_URL=https://snipermod.ir`
- `PORTALSHOP_SUPPORT_USERNAME=PIXORA1support`
- `PORTALSHOP_OWNER_ID=8928632411`

## وضعیت و محدودیت‌ها

- - API فعلاً فقط health و فهرست کاتالوگ را به‌صورت خواندنی ارائه می‌کند.
- رابط VORTEX از API کاتالوگ می‌خواند؛ اگر API در دسترس نباشد، کارت‌های پیش‌نمایش نمایش داده می‌شوند.
- احراز هویت Mini App، ثبت سفارش، پرداخت Stars، تأیید پرداخت، بازپرداخت و تحویل محصول هنوز پیاده‌سازی نشده‌اند.
- تا پایان پیاده‌سازی و آزمون پرداخت و تحویل، پول واقعی دریافت نکنید.
- فروش کالای دیجیتال داخل ربات/Mini App تلگرام باید با Telegram Stars انجام شود.

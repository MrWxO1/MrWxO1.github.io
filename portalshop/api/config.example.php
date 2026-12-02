<?php
declare(strict_types=1);

/*
 * Copy outside the public web root as config.php and set real values there.
 * Never commit secrets. Environment variables override these defaults.
 */
return [
    'app_env' => getenv('APP_ENV') ?: 'production',
    'app_url' => rtrim((string)(getenv('APP_URL') ?: 'https://snipermod.ir'), '/'),
    'db' => [
        'host' => getenv('DB_HOST') ?: 'localhost',
        'port' => (int)(getenv('DB_PORT') ?: 3306),
        'name' => getenv('DB_NAME') ?: '',
        'user' => getenv('DB_USER') ?: '',
        'password' => getenv('DB_PASSWORD') ?: '',
        'charset' => 'utf8mb4',
    ],
    'telegram' => [
        'bot_token' => getenv('TELEGRAM_BOT_TOKEN') ?: '',
        'webhook_secret' => getenv('TELEGRAM_WEBHOOK_SECRET') ?: '',
    ],
];
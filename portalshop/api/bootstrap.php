<?php
declare(strict_types=1);

/*
 * Production secrets belong outside public_html.
 * Expected cPanel path: /home/CPANEL_USER/vortex-private/config.php
 * Override with PORTALSHOP_CONFIG if the host uses another private path.
 */
$privateConfig = getenv('PORTALSHOP_CONFIG')
    ?: dirname(dirname(dirname(__DIR__))) . '/vortex-private/config.php';
$configPath = is_file($privateConfig) ? $privateConfig : __DIR__ . '/config.example.php';
$config = require $configPath;

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
header('X-Frame-Options: DENY');

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$allowedOrigin = rtrim((string)($config['app_url'] ?? ''), '/');
if ($origin !== '' && $allowedOrigin !== '' && hash_equals($allowedOrigin, rtrim($origin, '/'))) {
    header('Access-Control-Allow-Origin: ' . $allowedOrigin);
    header('Vary: Origin');
}
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'OPTIONS') {
    header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type, X-Telegram-Bot-Api-Secret-Token');
    http_response_code(204);
    exit;
}

function respond(int $status, array $data): never {
    http_response_code($status);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function db(): PDO {
    global $config;
    static $pdo = null;
    if ($pdo instanceof PDO) return $pdo;
    $d = $config['db'] ?? [];
    foreach (['host','name','user','password'] as $key) {
        if (!isset($d[$key]) || $d[$key] === '') {
            throw new RuntimeException('Database configuration is incomplete.');
        }
    }
    $dsn = sprintf('mysql:host=%s;port=%d;dbname=%s;charset=%s',
        $d['host'], (int)($d['port'] ?? 3306), $d['name'], $d['charset'] ?? 'utf8mb4');
    $pdo = new PDO($dsn, $d['user'], $d['password'], [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ]);
    return $pdo;
}

function request_method(): string {
    return strtoupper($_SERVER['REQUEST_METHOD'] ?? 'GET');
}

function request_path(): string {
    $path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
    $prefix = '/portalshop/api';
    if ($path === $prefix || str_starts_with($path, $prefix . '/')) {
        $path = substr($path, strlen($prefix));
    }
    return '/' . trim($path, '/');
}

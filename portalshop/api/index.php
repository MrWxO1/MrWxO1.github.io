<?php
declare(strict_types=1);
require __DIR__ . '/bootstrap.php';

try {
    $path = request_path();
    if (request_method() !== 'GET') {
        header('Allow: GET, OPTIONS');
        respond(405, ['ok' => false, 'error' => 'method_not_allowed']);
    }

    if ($path === '/' || $path === '/health') {
        // Health remains useful even before DB credentials are configured.
        try {
            db()->query('SELECT 1');
            respond(200, ['ok' => true, 'service' => 'PortalShop API', 'database' => 'connected']);
        } catch (Throwable $e) {
            respond(503, ['ok' => false, 'service' => 'PortalShop API', 'database' => 'not_ready']);
        }
    }

    if ($path === '/catalog') {
        $stmt = db()->query(
            "SELECT p.id, p.sku, p.title, p.description, p.product_type,
                    p.price_amount, p.price_currency, p.inventory_mode,
                    p.stock_quantity, c.slug AS category
             FROM products p
             JOIN categories c ON c.id = p.category_id
             WHERE p.status = 'active' AND c.is_active = 1
             ORDER BY c.sort_order, p.id DESC"
        );
        respond(200, ['ok' => true, 'products' => $stmt->fetchAll()]);
    }

    respond(404, ['ok' => false, 'error' => 'not_found']);
} catch (Throwable $e) {
    error_log('[PortalShop API] ' . $e->getMessage());
    respond(500, ['ok' => false, 'error' => 'internal_error']);
}
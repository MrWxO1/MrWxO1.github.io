INSERT INTO categories (slug, title_fa, is_active, sort_order) VALUES
('stars', 'ستاره تلگرام', 1, 1),
('ton', 'TON', 1, 2),
('premium', 'تلگرام پرمیوم', 1, 3),
('gifts', 'گیفت تلگرام', 1, 4),
('nft', 'NFT و یوزرنیم', 1, 5)
ON DUPLICATE KEY UPDATE title_fa = VALUES(title_fa), is_active = VALUES(is_active), sort_order = VALUES(sort_order);
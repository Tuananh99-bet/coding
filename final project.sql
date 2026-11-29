
INSERT INTO users (users_id, Username, email, password) VALUES 
('U001', 'Anh', 'Anh@example.com', 'password123'),
('U002', 'Binh', 'Binh@example.com', 'password456'),
('U003', 'Viet', 'Viet@example.com', 'password789');


INSERT INTO categories (type, category_id, name) VALUES 
('Expense', 1, 'Ăn uống'),
('Expense', 2, 'Di chuyển'),
('Income', 3, 'Lương');



INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES 
(1, 1, 50000.0, '2026-10-01'),
(2, 2, 20000.0, '2026-10-02'),
(3, 3, 15000000.0, '2026-10-05');



INSERT INTO reminder (user_id, deadline, title, amount) VALUES 
(1, '2026-10-15 18:00:00', 'Đóng tiền điện', 450000.0),
(2, '2026-10-20 09:00:00', 'Họp công ty', NULL),
(3, '2026-10-25 20:00:00', 'Trả tiền mua sách', 120000.0);


INSERT INTO budgets (category_id, user_id, amout_limit, month_year) VALUES 
(1, 1, 3000000.0, '2026-10'),
(2, 2, 1000000.0, '2026-10'),
(3, 3, 2000000.0, '2026-10');
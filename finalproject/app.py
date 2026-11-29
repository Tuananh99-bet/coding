
from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)
DB_FILE = 'final_project.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables based on schema
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        UniqueID INTEGER PRIMARY KEY AUTOINCREMENT,
        users_id TEXT NOT NULL,
        Username TEXT NOT NULL,
        email TEXT NOT NULL,
        password TEXT NOT NULL
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        name TEXT NOT NULL
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS budgets (
        budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        amount_limit REAL NOT NULL, 
        month_year TEXT NOT NULL,
        FOREIGN KEY (category_id) REFERENCES categories(category_id),
        FOREIGN KEY (user_id) REFERENCES users(UniqueID)
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category_id INTEGER NOT NULL,
        amount_limit REAL NOT NULL,
        date TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(UniqueID),
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
    )''')
    
    # Seed initial data if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (users_id, Username, email, password) VALUES ('U001', 'Anh', 'Anh@example.com', 'pass123')")
        cursor.execute("INSERT INTO users (users_id, Username, email, password) VALUES ('U002', 'Binh', 'Binh@example.com', 'pass456')")
        cursor.execute("INSERT INTO users (users_id, Username, email, password) VALUES ('U003', 'Viet', 'Viet@example.com', 'pass789')")
        
        cursor.execute("INSERT INTO categories (type, name) VALUES ('Expense', 'Ăn uống')")
        cursor.execute("INSERT INTO categories (type, name) VALUES ('Expense', 'Di chuyển')")
        cursor.execute("INSERT INTO categories (type, name) VALUES ('Income', 'Lương')")
        cursor.execute("INSERT INTO categories (type, name) VALUES ('Expense', 'Giải trí')")
        cursor.execute("INSERT INTO categories (type, name) VALUES ('Expense', 'Hóa đơn & Tiện ích')")
        
        # Sample Budgets (Month: 2026-10)
        cursor.execute("INSERT INTO budgets (category_id, user_id, amount_limit, month_year) VALUES (1, 1, 3000000.0, '2026-10')")
        cursor.execute("INSERT INTO budgets (category_id, user_id, amount_limit, month_year) VALUES (2, 1, 1500000.0, '2026-10')")
        cursor.execute("INSERT INTO budgets (category_id, user_id, amount_limit, month_year) VALUES (4, 1, 1000000.0, '2026-10')")
        cursor.execute("INSERT INTO budgets (category_id, user_id, amount_limit, month_year) VALUES (5, 1, 2000000.0, '2026-10')")
        
        # Sample Transactions for User 1 in October 2026
        cursor.execute("INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES (1, 1, 2100000.0, '2026-10-05')")
        cursor.execute("INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES (1, 1, 500000.0, '2026-10-12')")
        cursor.execute("INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES (1, 2, 1200000.0, '2026-10-08')")
        cursor.execute("INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES (1, 4, 1050000.0, '2026-10-15')")
        cursor.execute("INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES (1, 5, 800000.0, '2026-10-20')")
        
        conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    return jsonify([dict(c) for c in categories])

@app.route('/api/budgets', methods=['GET'])
def get_budgets():
    user_id = request.args.get('user_id', 1, type=int)
    month_year = request.args.get('month_year', '2026-10')
    
    conn = get_db_connection()
    
    # Query budgets joined with categories and aggregate spending from transactions
    query = '''
    SELECT 
        b.budget_id,
        b.category_id,
        b.user_id,
        b.amount_limit,
        b.month_year,
        c.name AS category_name,
        c.type AS category_type,
        COALESCE((
            SELECT SUM(t.amount_limit) 
            FROM transactions t 
            WHERE t.category_id = b.category_id 
              AND t.user_id = b.user_id 
              AND strftime('%Y-%m', t.date) = b.month_year
        ), 0.0) AS current_spent
    FROM budgets b
    JOIN categories c ON b.category_id = c.category_id
    WHERE b.user_id = ? AND b.month_year = ?
    ORDER BY b.budget_id DESC
    '''
    
    rows = conn.execute(query, (user_id, month_year)).fetchall()
    conn.close()
    
    budgets = [dict(r) for r in rows]
    return jsonify(budgets)

@app.route('/api/budgets', methods=['POST'])
def add_budget():
    data = request.json
    user_id = data.get('user_id', 1)
    category_id = data.get('category_id')
    amount_limit = data.get('amount_limit')
    month_year = data.get('month_year')

    if not category_id or not amount_limit or not month_year:
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db_connection()
    
    # Check if budget for category & month already exists
    existing = conn.execute(
        "SELECT budget_id FROM budgets WHERE user_id = ? AND category_id = ? AND month_year = ?",
        (user_id, category_id, month_year)
    ).fetchone()

    if existing:
        conn.close()
        return jsonify({'error': 'Ngân sách cho danh mục này trong tháng đã tồn tại!'}), 400

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO budgets (category_id, user_id, amount_limit, month_year) VALUES (?, ?, ?, ?)",
        (category_id, user_id, amount_limit, month_year)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    
    return jsonify({'message': 'Tạo ngân sách thành công!', 'budget_id': new_id}), 201

@app.route('/api/budgets/<int:budget_id>', methods=['PUT'])
def update_budget(budget_id):
    data = request.json
    amount_limit = data.get('amount_limit')
    category_id = data.get('category_id')
    month_year = data.get('month_year')

    conn = get_db_connection()
    conn.execute(
        "UPDATE budgets SET amount_limit = ?, category_id = ?, month_year = ? WHERE budget_id = ?",
        (amount_limit, category_id, month_year, budget_id)
    )
    conn.commit()
    conn.close()

    return jsonify({'message': 'Cập nhật ngân sách thành công!'})

@app.route('/api/budgets/<int:budget_id>', methods=['DELETE'])
def delete_budget(budget_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM budgets WHERE budget_id = ?", (budget_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Đã xoá ngân sách!'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)




from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Hàm kết nối cơ sở dữ liệu SQLite
def get_db_connection():
    conn = sqlite3.connect('final project.db')
    conn.row_factory = sqlite3.Row  # Giúp truy xuất dữ liệu dưới dạng dictionary theo tên cột
    return conn

# Route hiển thị danh sách và form thêm danh mục
@app.route('/categories', methods=['GET'])
def list_categories():
    conn = get_db_connection() 
    print(conn)
        # Truy vấn bảng categories theo cấu trúc cơ sở dữ liệu[cite: 1]
    categories = conn.execute('SELECT * FROM categories').fetchall()
    print(categories)
    conn.close()
    return render_template('categories.html', categories=categories)

# Route xử lý thêm danh mục mới
@app.route('/categories/add', methods=['POST'])
def add_category():
    category_type = request.form['type']  # 'Expense' hoặc 'Income'
    name = request.form['name']          # Tên danh mục (VD: Ăn uống, Di chuyển)[cite: 2]
    
    conn = get_db_connection()
    conn.execute('INSERT INTO categories (type, name) VALUES (?, ?)', (category_type, name))
    conn.commit()
    conn.close()
    
    return redirect(url_for('list_categories'))

if __name__ == '__main__':
    app.run(debug=True)
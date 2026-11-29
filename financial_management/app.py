from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date, timedelta
from pathlib import Path

app = Flask(__name__)
DB = Path(__file__).with_name('financial.db')
USER_ID = 1  # Tài khoản demo; thay bằng user đăng nhập sau này.


def query(sql, params=(), one=False):
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        result = conn.execute(sql, params)
        if sql.lstrip().upper().startswith('SELECT'):
            rows = result.fetchall()
            return (rows[0] if rows else None) if one else rows
        conn.commit()


@app.get('/')
def index():
    return render_template('index.html')







@app.get('/budgets')
def budgets_page():
    categories = query("SELECT * FROM categories WHERE LOWER(type) IN ('expense', 'chi', 'chi tiêu', 'expense category') ORDER BY name")
    if not categories:
        categories = query('SELECT * FROM categories ORDER BY name')
    budgets = query('''SELECT b.*, c.name AS category_name FROM budgets b
                       JOIN categories c ON c.category_id=b.category_id
                       WHERE b.user_id=? ORDER BY b.month_year DESC, b.budget_id DESC''', (USER_ID,))
    return render_template('budgets.html', categories=categories, budgets=budgets)


@app.get('/reminders')
def reminders_page():
    reminders = query('SELECT * FROM reminder WHERE user_id=? ORDER BY deadline, reminder_id', (USER_ID,))
    return render_template('reminders.html', reminders=reminders,
                           today=date.today().isoformat(),
                           soon=(date.today() + timedelta(days=3)).isoformat())


@app.post('/budget/add')
def add_budget():
    category_id = request.form['category_id']
    period = request.form['month_year'].strip()
    amount = float(request.form['amount'])
    if amount >= 0 and (len(period) == 4 or len(period) == 7):
        query('INSERT INTO budgets (category_id, user_id, amout_limit, month_year) VALUES (?, ?, ?, ?)',
              (category_id, USER_ID, amount, period))
    return redirect(url_for('budgets_page'))


@app.post('/budget/edit/<int:budget_id>')
def edit_budget(budget_id):
    amount = float(request.form['amount'])
    if amount >= 0:
        query('UPDATE budgets SET amout_limit=? WHERE budget_id=? AND user_id=?',
              (amount, budget_id, USER_ID))
    return redirect(url_for('budgets_page'))


@app.post('/budget/delete/<int:budget_id>')
def delete_budget(budget_id):
    query('DELETE FROM budgets WHERE budget_id=? AND user_id=?', (budget_id, USER_ID))
    return redirect(url_for('budgets_page'))


@app.post('/reminder/add')
def add_reminder():
    title = request.form['title'].strip()
    deadline = request.form['deadline']
    amount = float(request.form['amount'])
    if title and amount >= 0:
        query('INSERT INTO reminder (user_id, deadline, title, amount) VALUES (?, ?, ?, ?)',
              (USER_ID, deadline, title, amount))
    return redirect(url_for('reminders_page'))


@app.post('/reminder/delete/<int:reminder_id>')
def delete_reminder(reminder_id):
    query('DELETE FROM reminder WHERE reminder_id=? AND user_id=?', (reminder_id, USER_ID))
    return redirect(url_for('reminders_page'))






@app.get('/statistics')
def statistics():
    period = request.args.get('period', '').strip()  # Ví dụ: '2026-11' hoặc '2026' hoặc để trống

    sql = '''
        SELECT c.category_id, c.name AS category_name,
               COALESCE(SUM(t.amount_limit), 0) AS total_spent
        FROM categories c
        LEFT JOIN transactions t
            ON c.category_id = t.category_id
            AND t.user_id = ?
    '''
    params = [USER_ID]

    if period:
        sql += ' AND t.date LIKE ?'
        params.append(f'{period}%')

    sql += '''
        WHERE LOWER(c.type) IN ('expense', 'chi', 'chi tiêu', 'expense category')
        GROUP BY c.category_id, c.name
        ORDER BY total_spent DESC, c.name ASC
    '''

    stats = query(sql, params)
    grand_total = sum(row['total_spent'] or 0 for row in stats)

    return render_template(
        'statistics.html',
        stats=stats,
        grand_total=grand_total,
        period=period
    )



INCOME_TYPES = ('income', 'thu', 'thu nhập')
EXPENSE_TYPES = ('expense', 'chi', 'chi tiêu', 'expense category')


def get_category_kind(cat_type):
    t = (cat_type or '').strip().lower()
    if t in INCOME_TYPES:
        return 'income'
    return 'expense'


@app.get('/balance')
def balance():
    categories = query('SELECT * FROM categories ORDER BY type, name')

    rows = query('''
        SELECT t.transaction_id, t.category_id, t.amount_limit, t.date,
               c.name AS category_name, c.type AS category_type
        FROM transactions t
        JOIN categories c ON c.category_id = t.category_id
        WHERE t.user_id = ?
        ORDER BY t.date DESC, t.transaction_id DESC
    ''', (USER_ID,))

    total_income = 0.0
    total_expense = 0.0
    transactions = []

    for r in rows:
        kind = get_category_kind(r['category_type'])
        amt = float(r['amount_limit'] or 0)
        if kind == 'income':
            total_income += amt
        else:
            total_expense += amt

        transactions.append({
            'transaction_id': r['transaction_id'],
            'category_name': r['category_name'],
            'category_type': r['category_type'],
            'kind': kind,
            'amount_limit': amt,
            'date': r['date'] or ''
        })

    current_balance = total_income - total_expense

    return render_template(
        'balance.html',
        categories=categories,
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        current_balance=current_balance,
        today=date.today().isoformat()
    )


@app.post('/transaction/add')
def add_transaction():
    category_id = request.form['category_id']
    amount = float(request.form['amount'])
    tx_date = request.form['date'].strip()

    if amount > 0 and tx_date:
        query(
            'INSERT INTO transactions (user_id, category_id, amount_limit, date) VALUES (?, ?, ?, ?)',
            (USER_ID, category_id, amount, tx_date)
        )
    return redirect(url_for('balance'))


@app.post('/transaction/delete/<int:transaction_id>')
def delete_transaction(transaction_id):
    query('DELETE FROM transactions WHERE transaction_id=? AND user_id=?', (transaction_id, USER_ID))
    return redirect(url_for('balance'))


if __name__ == '__main__':
    app.run(debug=True)


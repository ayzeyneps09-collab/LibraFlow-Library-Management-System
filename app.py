from flask import Flask, render_template, request, jsonify
from datetime import date, timedelta
import mysql.connector
import os

app = Flask(__name__)

# ─── DB CONFIG ───────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',         # Change to your MySQL username
    'password': '210902?',         # Change to your MySQL password
    'database': 'library_db',
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

# ─── PAGES ───────────────────────────────────────────────────
@app.route('/')
def dashboard():
    return render_template('index.html', page='dashboard')

@app.route('/books')
def books_page():
    return render_template('index.html', page='books')

@app.route('/members')
def members_page():
    return render_template('index.html', page='members')

@app.route('/search')
def search_page():
    return render_template('index.html', page='search')

@app.route('/borrow')
def borrow_page():
    return render_template('index.html', page='borrow')

@app.route('/return')
def return_page():
    return render_template('index.html', page='return')

@app.route('/loans')
def loans_page():
    return render_template('index.html', page='loans')


# ─── API: DASHBOARD ──────────────────────────────────────────
@app.route('/api/dashboard')
def api_dashboard():
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS cnt FROM books")
    total_books = cur.fetchone()['cnt']

    cur.execute("SELECT COUNT(*) AS cnt FROM members")
    total_members = cur.fetchone()['cnt']

    cur.execute("SELECT COUNT(*) AS cnt FROM loans WHERE status IN ('Borrowed','Overdue')")
    active_loans = cur.fetchone()['cnt']

    # Update overdue status
    cur.execute("UPDATE loans SET status='Overdue' WHERE status='Borrowed' AND due_date < CURDATE()")
    db.commit()

    cur.execute("SELECT COUNT(*) AS cnt FROM loans WHERE status='Overdue'")
    overdue = cur.fetchone()['cnt']

    cur.execute("""
        SELECT l.loan_id, m.name AS member, b.title, l.due_date, l.status
        FROM loans l
        JOIN members m ON l.member_id = m.member_id
        JOIN books b ON l.isbn = b.isbn
        WHERE l.status IN ('Borrowed','Overdue')
        ORDER BY l.due_date ASC LIMIT 10
    """)
    active = cur.fetchall()

    cur.execute("""
        SELECT l.loan_id, m.name AS member, b.title, l.return_date
        FROM loans l
        JOIN members m ON l.member_id = m.member_id
        JOIN books b ON l.isbn = b.isbn
        WHERE l.status = 'Returned'
        ORDER BY l.return_date DESC LIMIT 5
    """)
    returned = cur.fetchall()

    cur.execute("""
        SELECT l.loan_id, m.name AS member, b.title, l.due_date,
               DATEDIFF(CURDATE(), l.due_date) AS days_late
        FROM loans l
        JOIN members m ON l.member_id = m.member_id
        JOIN books b ON l.isbn = b.isbn
        WHERE l.status = 'Overdue'
    """)
    overdue_list = cur.fetchall()

    cur.execute("SELECT title, available_copies, total_copies FROM books ORDER BY title")
    inventory = cur.fetchall()

    cur.close(); db.close()

    def fmt(row):
        for k, v in row.items():
            if hasattr(v, 'isoformat'):
                row[k] = v.isoformat() if v else None
        return row

    return jsonify({
        'total_books': total_books,
        'total_members': total_members,
        'active_loans': active_loans,
        'overdue': overdue,
        'active_list': [fmt(r) for r in active],
        'returned_list': [fmt(r) for r in returned],
        'overdue_list': [fmt(r) for r in overdue_list],
        'inventory': inventory
    })


# ─── API: BOOKS ───────────────────────────────────────────────
@app.route('/api/books', methods=['GET'])
def api_get_books():
    q = request.args.get('q', '')
    genre = request.args.get('genre', '')
    db = get_db()
    cur = db.cursor(dictionary=True)
    sql = "SELECT * FROM books WHERE 1=1"
    params = []
    if q:
        sql += " AND (title LIKE %s OR author LIKE %s OR isbn LIKE %s)"
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    if genre:
        sql += " AND genre = %s"
        params.append(genre)
    sql += " ORDER BY title"
    cur.execute(sql, params)
    books = cur.fetchall()
    cur.close(); db.close()
    return jsonify(books)

@app.route('/api/books', methods=['POST'])
def api_add_book():
    data = request.json
    db = get_db()
    cur = db.cursor()
    try:
        cur.execute("""
            INSERT INTO books (isbn, title, author, genre, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (data['isbn'], data['title'], data['author'], data['genre'],
              data['total_copies'], data['total_copies']))
        db.commit()
        cur.close(); db.close()
        return jsonify({'success': True, 'message': f"Book '{data['title']}' added!"})
    except mysql.connector.IntegrityError:
        cur.close(); db.close()
        return jsonify({'success': False, 'message': 'ISBN already exists!'}), 400

@app.route('/api/books/<isbn>', methods=['DELETE'])
def api_delete_book(isbn):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) AS cnt FROM loans WHERE isbn=%s AND status IN ('Borrowed','Overdue')", (isbn,))
    if cur.fetchone()['cnt'] > 0:
        cur.close(); db.close()
        return jsonify({'success': False, 'message': 'Book is currently on loan!'}), 400
    cur.execute("DELETE FROM books WHERE isbn=%s", (isbn,))
    db.commit()
    cur.close(); db.close()
    return jsonify({'success': True, 'message': 'Book deleted.'})


# ─── API: MEMBERS ────────────────────────────────────────────
@app.route('/api/members', methods=['GET'])
def api_get_members():
    q = request.args.get('q', '')
    db = get_db()
    cur = db.cursor(dictionary=True)
    sql = """
        SELECT m.*, COUNT(CASE WHEN l.status IN ('Borrowed','Overdue') THEN 1 END) AS active_loans
        FROM members m
        LEFT JOIN loans l ON m.member_id = l.member_id
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (m.name LIKE %s OR m.email LIKE %s OR m.member_id LIKE %s)"
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    sql += " GROUP BY m.member_id ORDER BY m.name"
    cur.execute(sql, params)
    members = cur.fetchall()
    cur.close(); db.close()
    return jsonify(members)

@app.route('/api/members', methods=['POST'])
def api_add_member():
    data = request.json
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*)+1 AS next_id FROM members")
    next_id = cur.fetchone()['next_id']
    member_id = f"M{next_id:03d}"
    try:
        cur.execute("INSERT INTO members (member_id, name, email, phone) VALUES (%s,%s,%s,%s)",
                    (member_id, data['name'], data['email'], data.get('phone','')))
        db.commit()
        cur.close(); db.close()
        return jsonify({'success': True, 'message': f"Member added! ID: {member_id}", 'member_id': member_id})
    except Exception as e:
        cur.close(); db.close()
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/members/<member_id>', methods=['DELETE'])
def api_delete_member(member_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) AS cnt FROM loans WHERE member_id=%s AND status IN ('Borrowed','Overdue')", (member_id,))
    if cur.fetchone()['cnt'] > 0:
        cur.close(); db.close()
        return jsonify({'success': False, 'message': 'Member has active loans!'}), 400
    cur.execute("DELETE FROM members WHERE member_id=%s", (member_id,))
    db.commit()
    cur.close(); db.close()
    return jsonify({'success': True, 'message': 'Member removed.'})


# ─── API: SEARCH ──────────────────────────────────────────────
@app.route('/api/search', methods=['GET'])
def api_search():
    q = request.args.get('q', '')
    genre = request.args.get('genre', '')
    avail = request.args.get('avail', '')
    db = get_db()
    cur = db.cursor(dictionary=True)
    sql = "SELECT * FROM books WHERE 1=1"
    params = []
    if q:
        sql += " AND (title LIKE %s OR author LIKE %s OR isbn LIKE %s OR genre LIKE %s)"
        params += [f'%{q}%']*4
    if genre:
        sql += " AND genre=%s"; params.append(genre)
    if avail == 'yes':
        sql += " AND available_copies > 0"
    elif avail == 'no':
        sql += " AND available_copies = 0"
    sql += " ORDER BY title"
    cur.execute(sql, params)
    books = cur.fetchall()
    cur.close(); db.close()
    return jsonify(books)


# ─── API: LOANS ───────────────────────────────────────────────
@app.route('/api/loans', methods=['GET'])
def api_get_loans():
    q = request.args.get('q', '')
    status = request.args.get('status', '')
    db = get_db()
    cur = db.cursor(dictionary=True)

    # Auto-update overdue
    cur.execute("UPDATE loans SET status='Overdue' WHERE status='Borrowed' AND due_date < CURDATE()")
    db.commit()

    sql = """
        SELECT l.loan_id, l.member_id, m.name AS member_name,
               l.isbn, b.title AS book_title,
               l.borrow_date, l.due_date, l.return_date, l.status
        FROM loans l
        JOIN members m ON l.member_id = m.member_id
        JOIN books b ON l.isbn = b.isbn
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (m.name LIKE %s OR b.title LIKE %s OR l.loan_id LIKE %s)"
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    if status:
        sql += " AND l.status=%s"; params.append(status)
    sql += " ORDER BY l.loan_id DESC"
    cur.execute(sql, params)
    loans = cur.fetchall()

    def fmt(row):
        for k, v in row.items():
            if hasattr(v, 'isoformat'):
                row[k] = v.isoformat() if v else None
        return row

    cur.close(); db.close()
    return jsonify([fmt(r) for r in loans])

@app.route('/api/loans/active', methods=['GET'])
def api_active_loans():
    q = request.args.get('q', '')
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("UPDATE loans SET status='Overdue' WHERE status='Borrowed' AND due_date < CURDATE()")
    db.commit()
    sql = """
        SELECT l.loan_id, l.member_id, m.name AS member_name,
               l.isbn, b.title AS book_title,
               l.borrow_date, l.due_date, l.status
        FROM loans l
        JOIN members m ON l.member_id = m.member_id
        JOIN books b ON l.isbn = b.isbn
        WHERE l.status IN ('Borrowed','Overdue')
    """
    params = []
    if q:
        sql += " AND (m.name LIKE %s OR b.title LIKE %s OR l.loan_id LIKE %s)"
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    sql += " ORDER BY l.due_date ASC"
    cur.execute(sql, params)
    loans = cur.fetchall()

    def fmt(row):
        for k, v in row.items():
            if hasattr(v, 'isoformat'):
                row[k] = v.isoformat() if v else None
        return row

    cur.close(); db.close()
    return jsonify([fmt(r) for r in loans])

@app.route('/api/borrow', methods=['POST'])
def api_borrow():
    data = request.json
    member_id = data.get('member_id')
    isbn = data.get('isbn')
    db = get_db()
    cur = db.cursor(dictionary=True)

    # Check availability
    cur.execute("SELECT available_copies, title FROM books WHERE isbn=%s", (isbn,))
    book = cur.fetchone()
    if not book or book['available_copies'] < 1:
        cur.close(); db.close()
        return jsonify({'success': False, 'message': 'No copies available!'}), 400

    borrow_date = date.today()
    due_date = borrow_date + timedelta(days=14)

    # Create loan
    cur.execute("""
        INSERT INTO loans (member_id, isbn, borrow_date, due_date, status)
        VALUES (%s, %s, %s, %s, 'Borrowed')
    """, (member_id, isbn, borrow_date, due_date))

    # Decrease available copies
    cur.execute("UPDATE books SET available_copies = available_copies - 1 WHERE isbn=%s", (isbn,))
    db.commit()

    cur.execute("SELECT name FROM members WHERE member_id=%s", (member_id,))
    member = cur.fetchone()
    cur.close(); db.close()

    return jsonify({
        'success': True,
        'message': f"Book issued to {member['name']}! Due: {due_date.strftime('%b %d, %Y')}",
        'due_date': due_date.isoformat()
    })

@app.route('/api/return/<loan_id>', methods=['POST'])
def api_return(loan_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM loans WHERE loan_id=%s AND status IN ('Borrowed','Overdue')", (loan_id,))
    loan = cur.fetchone()
    if not loan:
        cur.close(); db.close()
        return jsonify({'success': False, 'message': 'Loan not found or already returned.'}), 400

    return_date = date.today()
    cur.execute("UPDATE loans SET status='Returned', return_date=%s WHERE loan_id=%s", (return_date, loan_id))
    cur.execute("UPDATE books SET available_copies = available_copies + 1 WHERE isbn=%s", (loan['isbn'],))
    db.commit()

    cur.execute("SELECT title FROM books WHERE isbn=%s", (loan['isbn'],))
    book = cur.fetchone()
    cur.close(); db.close()

    return jsonify({'success': True, 'message': f"'{book['title']}' returned successfully! Inventory updated."})


# ─── API: FORM DATA ──────────────────────────────────────────
@app.route('/api/form-data')
def api_form_data():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT member_id, name FROM members ORDER BY name")
    members = cur.fetchall()
    cur.execute("SELECT isbn, title, available_copies FROM books WHERE available_copies > 0 ORDER BY title")
    books = cur.fetchall()
    cur.close(); db.close()
    return jsonify({'members': members, 'books': books})


if __name__ == '__main__':
    app.run(debug=True, port=5001)

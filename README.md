
# 📚 LibraFlow – Library Management System

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-green)
![MySQL](https://img.shields.io/badge/MySQL-Database-orange)
![Status](https://img.shields.io/badge/Status-Completed-success)

A modern Library Management System developed using **Python Flask**, **MySQL**, **HTML**, **CSS**, and **JavaScript**.

---

#  Features

##  Book Management

* Add new books
* Delete books
* Search books
* Manage inventory
* Track available copies

##  Member Management

* Register library members
* Delete members
* Search members
* Auto-generated Member IDs

##  Circulation System

* Borrow books
* Return books
* Automatic due date calculation (14 days)
* Active loan tracking
* Inventory updates after borrowing and returning

##  Loan History

* View complete loan history
* Borrowed status tracking
* Returned status tracking
* Overdue status detection
* Search and filtering support

##  Dashboard

* Total books
* Total members
* Active loans
* Overdue loans
* Inventory overview

---


#  Project Structure

```text
library_system/
│
├── app.py
├── setup.sql
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   └── index.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

---

# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/yourusername/libraflow.git
cd libraflow
```

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## 3. Create the Database

```bash
mysql -u root -p < setup.sql
```

Or run the contents of `setup.sql` using MySQL Workbench.

## 4. Configure Database Credentials

Edit the database configuration inside `app.py`:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "library_db"
}
```

## 5. Run the Application

```bash
python app.py
```

## 6. Open in Browser

```text
http://127.0.0.1:5000
```

---

# 🗄 Database Tables

## books

| Column           | Description      |
| ---------------- | ---------------- |
| isbn             | Book ISBN        |
| title            | Book title       |
| author           | Author name      |
| genre            | Book genre       |
| total_copies     | Total copies     |
| available_copies | Available copies |

## members

| Column    | Description   |
| --------- | ------------- |
| member_id | Member ID     |
| name      | Member name   |
| email     | Email address |
| phone     | Phone number  |

## loans

| Column      | Description                   |
| ----------- | ----------------------------- |
| loan_id     | Loan ID                       |
| member_id   | Borrowing member              |
| isbn        | Borrowed book                 |
| borrow_date | Borrow date                   |
| due_date    | Due date                      |
| return_date | Return date                   |
| status      | Borrowed / Returned / Overdue |

---

#  API Endpoints

| Method | Endpoint              | Description             |
| ------ | --------------------- | ----------------------- |
| GET    | /api/dashboard        | Dashboard statistics    |
| GET    | /api/books            | List books              |
| POST   | /api/books            | Add a new book          |
| DELETE | /api/books/<isbn>     | Delete a book           |
| GET    | /api/members          | List members            |
| POST   | /api/members          | Add a new member        |
| DELETE | /api/members/<id>     | Delete a member         |
| GET    | /api/search           | Search books            |
| GET    | /api/loans            | Loan history            |
| GET    | /api/loans/active     | Active loans            |
| POST   | /api/borrow           | Borrow a book           |
| POST   | /api/return/<loan_id> | Return a book           |
| GET    | /api/form-data        | Load form dropdown data |

---


#  Sample Data Included

The project includes sample books and members for testing:

### Books

* 1984
* A Brief History of Time
* Sapiens
* The Great Gatsby
* The Pragmatic Programmer
* To Kill a Mockingbird

### Members

* Alice Johnson
* Bob Martinez
* Carol Williams

---

#  Author

**Zeynep Aydoğan**

Computer Engineering Student
 LibraFlow Library Management System

---

# 📄 License

This project was developed for educational and academic purposes.

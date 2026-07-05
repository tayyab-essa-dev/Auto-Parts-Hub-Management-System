# 🚗 Auto Parts Hub Management System

A web-based inventory and billing management system developed using Flask and MySQL. The system helps auto parts shops manage inventory, suppliers, sales, reports, and billing efficiently.

---

## 📌 Features

### 🔐 Authentication & Security
- User Login and Signup System
- Password Hashing using Werkzeug
- Session-Based Authentication
- Role-Based Access (Admin & Staff)

### 📦 Inventory Management
- Add New Auto Parts
- View All Parts
- Search Items
- Delete Items
- Low Stock Monitoring

### 💰 Billing System
- Create Customer Bills
- Add Multiple Products
- Automatic Total Calculation
- Generate Printable Invoice
- Download Invoice as PDF

### 📊 Reports Dashboard
- View Sales Reports
- Filter Reports by Date
- Search Customer Records
- Print Sales Reports

### 👥 User Roles

#### Admin
- Dashboard Access
- Add/Delete Parts
- Billing Management
- Sales Reports


#### Staff
- Limited Dashboard
- View Parts
- Billing System
- Reports Access

---

## 🛠 Technologies Used

- Python
- Flask
- MySQL
- HTML5
- CSS3
- JavaScript
- Flask-MySQLdb
- Werkzeug
- pdfkit

---

## 📂 Project Structure

AUTO PARTS HUB 
```text
├── app.py  
├── requirements.txt  
├── README.md  
├── .gitignore  

├── database/
│   └── autopartsdb.sql

├── templates/  
│   ├── add_part.html  
│   ├── base.html  
│   ├── billing.html  
│   ├── dashboard.html  
│   ├── login.html  
│   ├── pdf_invoice.html  
│   ├── print_bill.html  
│   ├── reports.html  
│   ├── signup.html  
│   ├── staff_dashboard.html  
│   └── view_parts.html  

├── static/  
│   ├── css/  
│   └── js/  

└── screenshots/  
    ├── Admin_login.png  
    ├── Signup.png  
    ├── Admin_dashboard.png  
    ├── Addpart.png  
    ├── View_all_parts.png  
    ├── Bill_making.png  
    ├── Bill_preview.png  
    ├── Sales_reports.png  
    ├── Staff_dashboard.png  
    └── Staff_login.png  
```
---

## ⚙ Installation

### 1. Create Virtual Environment

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Import Database

Import the following file into MySQL Workbench or phpMyAdmin:

```text
autopartsdb.sql
```

### 5. Configure Database

Update the database settings inside `app.py`:

```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'your_password'
app.config['MYSQL_DB'] = 'autopartsdb'
```

### 6. Run Application

```bash
python app.py
```

Open in your browser:

```text
http://127.0.0.1:5000
```

---

## 📸 Screenshots

### Login Page

![Admin Login](screenshots/Admin_login.png)
![Staff Login](screenshots/Staff_login.png)

### Signup Page

![Signup Page](screenshots/Signup.png)

### Admin Dashboard

![Admin Dashboard](screenshots/Admin_dashboard.png)
![Staff Dashboard](screenshots/Staff_dashboard.png)

### Add New Part

![Add Part](screenshots/Addpart.png)

### View All Parts

![View Parts](screenshots/View_all_parts.png)

### Billing System

![Billing](screenshots/Bill_making.png)
![Bill Preview](screenshots/Bill_preview.png)

### Sales Reports

![Reports](screenshots/Sales_reports.png)

---

## 👨‍💻 Developer

Developed by Tayyab Essa as a semester project to practice Flask, MySQL, and full-stack web development concepts.
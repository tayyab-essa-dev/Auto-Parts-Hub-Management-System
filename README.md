# Auto Parts Hub Management System

A web-based Auto Parts Management System developed using Python, Flask, MySQL, HTML, CSS, and JavaScript. The system helps manage inventory, billing, sales reports, and user roles for auto parts businesses.

## Features

- User Authentication (Login & Signup)
- Admin and Staff Roles
- Dashboard with Business Statistics
- Add, View, Search, and Delete Auto Parts
- Inventory Management
- Billing System
- PDF Invoice Generation
- Sales Reports with Search and Date Filters
- Stock Management (In Stock / Out of Stock)
- Low Stock Alerts

## Technologies Used

### Backend
- Python
- Flask
- Flask-MySQLdb
- Werkzeug
- PDFKit

### Database
- MySQL

### Frontend
- HTML5
- CSS3
- JavaScript
- Jinja2 Templates

## Project Structure

```text
AutoPartsHub/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── autopartsdb.sql
│
├── static/
│   ├── css/
│   └── images/
│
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
│   └── other templates
│
└── screenshots/
```

## Installation

### Clone the Repository

```bash
git clone https://github.com/your-username/AutoPartsHub.git
cd AutoPartsHub
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure MySQL

Create a MySQL database named:

```sql
CREATE DATABASE autopartsdb;
```

Import the provided SQL file:

```bash
autopartsdb.sql
```

Update the database configuration inside `app.py`:

```python
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "YOUR_PASSWORD"
app.config["MYSQL_DB"] = "autopartsdb"
```

### Run the Application

```bash
python app.py
```

The application will run at:

```text
http://127.0.0.1:5000
```

## User Roles

### Admin

- Manage inventory
- Add and delete parts
- Generate reports
- View business statistics
- Access billing system

### Staff

- View inventory
- Create bills
- Access reports
- Limited system permissions

## Screenshots

###Signup Page
screenshots/Signup.png


### 🔐Login Page
screenshots/Admin_login.png
screenshots/Staff_login.png


### 📊Dashboard
screenshots/Admin_dashboard.png
screenshots/Staff_dashboard.png


### 📦Add New Parts
screenshots/Addpart.png

### 📦View All Parts
screenshots/View_items.png


### 🛒Billing System
screenshots/Bill_making.png
screenshots/Bill_preview.png


### 📑Sales Report Page
screenshots/Sales_reports.png


## Future Improvements

- Password Hashing for Better Security
- Environment Variables for Sensitive Data
- Email Notifications
- Supplier Management Module
- Customer Management Module
- Barcode Scanner Integration
- Thermal Receipt Printer Support

## Author

**Tayyab Essa**

BS Software Engineering Student

Technologies:
- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript

LinkedIn:
https://www.linkedin.com/in/tayyab-essa-dev/

GitHub:
https://github.com/tayyab-essa-dev

---

This project was developed as a learning and portfolio project to gain practical experience in full-stack web development using Flask and MySQL.
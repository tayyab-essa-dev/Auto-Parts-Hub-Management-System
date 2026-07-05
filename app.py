from werkzeug.security import check_password_hash
from flask import Flask, jsonify, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL
from datetime import datetime


app = Flask(__name__)

# =====================
# CONFIGURATION
# =====================
app.config["MYSQL_HOST"] = "127.0.0.1"
app.config["MYSQL_PORT"] = 3306
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "Tdr#@302"
app.config["MYSQL_DB"] = "autopartsdb"

mysql = MySQL(app)
app.secret_key = "autopartshub_secret"


# =====================
# HOME
# =====================
@app.route("/")
def home():
    return redirect("/login")


# =====================
# LOGIN
# =====================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"].strip()

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, username, password, role FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        cursor.close()

        if user:

            if user[2] == password:

                session["user"] = username
                session["user_id"] = user[0]
                session["role"] = user[3].strip().lower()

                if session["role"] == "admin":
                    return redirect("/dashboard")
                else:
                    return redirect("/staff_dashboard")

        return "Invalid credentials!"

    return render_template("login.html")


# =====================
# SIGNUP
# =====================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        cursor = mysql.connection.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (username, password, "staff")
            )
            mysql.connection.commit()
        except:
            return "Username already exists!"

        cursor.close()
        return redirect("/login")

    return render_template("signup.html")


# =====================
# DASHBOARD
# =====================
@app.route("/dashboard")
def dashboard():

    # 🔐 LOGIN CHECK (SAFE + STANDARD)
    if "user_id" not in session:
        return redirect(url_for("login"))

    # 🔐 ROLE CHECK (ADMIN ONLY)
    if session.get("role") != "admin":
        return "Access Denied", 403

    cursor = mysql.connection.cursor()

    # 📦 TOTAL ITEMS
    cursor.execute("SELECT COUNT(*) FROM items")
    total_items = cursor.fetchone()[0] or 0

    # 💰 TOTAL INVESTMENT
    cursor.execute("SELECT SUM(total_original_price) FROM items")
    total_investment = cursor.fetchone()[0] or 0

    # 📈 TOTAL PROFIT
    cursor.execute("SELECT SUM(profit) FROM items")
    total_profit = cursor.fetchone()[0] or 0

    # 📊 TOTAL STOCK
    cursor.execute("SELECT SUM(quantity) FROM items")
    total_stock = cursor.fetchone()[0] or 0

    # ⚠ LOW STOCK
    cursor.execute("SELECT COUNT(*) FROM items WHERE quantity < 5")
    low_stock = cursor.fetchone()[0] or 0

    # 🚚 SUPPLIERS
    cursor.execute("SELECT COUNT(DISTINCT supplier) FROM items")
    total_suppliers = cursor.fetchone()[0] or 0

    cursor.close()

    return render_template(
        "dashboard.html",
        total_items=total_items,
        total_investment=total_investment,
        total_profit=total_profit,
        total_stock=total_stock,
        low_stock=low_stock,
        total_suppliers=total_suppliers
    )

# =====================
# STAFF DASHBOARD
# =====================
@app.route("/staff_dashboard")
def staff_dashboard():
    if not session.get("user_id"):
        return redirect("/login")

    if session.get("role") != "staff":
        return "Access Denied", 403

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM items")
    total_items = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(quantity) FROM items")
    total_stock = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM items WHERE quantity < 5")
    low_stock = cursor.fetchone()[0] or 0

    cursor.close()

    return render_template(
        "staff_dashboard.html",
        total_items=total_items,
        total_stock=total_stock,
        low_stock=low_stock
    )


# =====================
# ADD PART
# =====================
@app.route("/add_part", methods=["GET", "POST"])
def add_part():

    if not session.get("user_id"):
        return redirect("/login")

    if session.get("role") != "admin":
        return "Access Denied"

    if request.method == "POST":

        item_name = request.form["item_name"].strip()
        supplier = request.form["supplier"].strip()
        quantity = int(request.form["quantity"])
        original_price = float(request.form["original_price"])
        selling_price = float(request.form["selling_price"])

        total_original_price = quantity * original_price
        profit = (selling_price - original_price) * quantity

        date_added = datetime.now()

        cursor = mysql.connection.cursor()

        try:
            # 🔍 CHECK EXISTING ITEM
            cursor.execute("""
                SELECT id, quantity FROM items 
                WHERE item_name=%s AND supplier=%s
            """, (item_name, supplier))

            existing = cursor.fetchone()

            if existing:
                item_id = existing[0]

                # 🔥 UPDATE EXISTING ITEM (MERGE STOCK)
                cursor.execute("""
                    UPDATE items
                    SET quantity = quantity + %s,
                        original_price = %s,
                        selling_price = %s,
                        total_original_price = (quantity + %s) * %s,
                        profit = (%s - %s) * (quantity + %s),
                        status = 'in_stock'
                    WHERE id = %s
                """, (
                    quantity,
                    original_price,
                    selling_price,
                    quantity, original_price,
                    selling_price, original_price, quantity,
                    item_id
                ))

            else:
                # 🔥 INSERT NEW ITEM
                cursor.execute("""
                    INSERT INTO items 
                    (item_name, supplier, quantity, original_price, selling_price, total_original_price, profit, date_added, status)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'in_stock')
                """, (
                    item_name, supplier, quantity,
                    original_price, selling_price,
                    total_original_price, profit, date_added
                ))

            mysql.connection.commit()

        except Exception as e:
            mysql.connection.rollback()
            return f"Error: {e}"

        finally:
            cursor.close()

        return redirect("/dashboard")

    return render_template("add_part.html")






# =====================
# DOWNLOAD BILL
# =====================
import pdfkit
from flask import make_response

@app.route("/download_bill/<int:sale_id>")
def download_bill(sale_id):

    if not session.get("user_id"):
        return redirect("/login")

    cursor = mysql.connection.cursor()

  
    cursor.execute("""
        SELECT bill_id, total_amount, date, customer_name, seller_name
        FROM sales
        WHERE bill_id = %s
    """, (sale_id,))
    sale = cursor.fetchone()

    
    cursor.execute("""
        SELECT i.item_name, si.quantity, si.price, si.subtotal
        FROM sale_items si
        JOIN items i ON i.id = si.item_id
        WHERE si.sale_id = %s
    """, (sale_id,))
    items = cursor.fetchall()

    cursor.close()

  
    rendered = render_template(
        "pdf_invoice.html",
        sale=sale,
        items=items
    )

   
    config = pdfkit.configuration(
        wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
    )

    pdf = pdfkit.from_string(rendered, False, configuration=config)

    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=invoice_{sale_id}.pdf'

    return response








# =====================
# VIEW PARTS
# =====================
@app.route("/view_parts")
def view_parts():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    role = session.get("role")

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT id, item_name, supplier, quantity,
               original_price, selling_price, date_added
        FROM items
    """)

    data = cursor.fetchall()
    cursor.close()

    parts = []

    for row in data:

        qty = row[3] or 0
        op = float(row[4] or 0)
        sp = float(row[5] or 0)

        parts.append({
            "id": row[0],
            "item_name": row[1],
            "supplier": row[2],
            "quantity": qty,
            "original_price": op,
            "selling_price": sp,
            "total_original_price": qty * op,
            "profit": (sp - op) * qty,
            "date_added": row[6],
            "stock_status": "In Stock" if qty > 0 else "Out of Stock"
        })

    return render_template("view_parts.html", parts=parts, role=role)

# =====================
# SEARCH PART
# =====================
@app.route("/search_parts")
def search_parts():

    if not session.get("user_id"):
        return {"data": []}

    role = session.get("role")
    search = request.args.get("q", "")

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT id, item_name, supplier, quantity,
               original_price, selling_price, date_added
        FROM items
        WHERE item_name LIKE %s
    """, ('%' + search + '%',))

    data = cursor.fetchall()
    cursor.close()

    results = []

    for row in data:

        qty = row[3] or 0
        op = float(row[4] or 0)
        sp = float(row[5] or 0)

        if role == "staff":
            results.append({
                "item_name": row[1],
                "quantity": qty,
                "selling_price": sp
            })
        else:
            results.append({
                "id": row[0],
                "item_name": row[1],
                "supplier": row[2],
                "quantity": qty,
                "original_price": op,
                "selling_price": sp,
                "date_added": str(row[6])
            })

    return {"data": results}





# =====================
# DELETE PART
# =====================
@app.route("/delete_part/<int:id>")
def delete_part(id):

    if not session.get("user_id"):
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    cursor = mysql.connection.cursor()

    try:
        # 🔥 remove child records first
        cursor.execute("DELETE FROM sale_items WHERE item_id=%s", (id,))

        # 🔥 delete item
        cursor.execute("DELETE FROM items WHERE id=%s", (id,))

        mysql.connection.commit()

    except Exception as e:
        mysql.connection.rollback()
        return f"Error: {e}"

    finally:
        cursor.close()

    return redirect(url_for("view_parts"))





# =====================
# BILLING
# =====================
@app.route("/billing")
def billing():
    if not session.get("user_id"):
        return redirect("/login")

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, item_name, selling_price FROM items")
    items = cursor.fetchall()
    cursor.close()

    return render_template("billing.html", items=items)


# =====================
# CREATE BILL
# =====================
@app.route("/create_bill", methods=["POST"])
def create_bill():

    if not session.get("user_id"):
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()

    items = data.get("items", [])
    customer_name = data.get("customer_name")
    user_id = session.get("user_id")
    seller_name = session.get("user")

    if not items:
        return jsonify({"error": "No items in bill"}), 400

    cursor = mysql.connection.cursor()

    try:

        # ======================
        # 1. STOCK CHECK FIRST
        # ======================
        for i in items:

            cursor.execute("SELECT quantity FROM items WHERE id=%s", (i["item_id"],))
            result = cursor.fetchone()

            if not result:
                return jsonify({"error": "Item not found"}), 400

            available = result[0]
            qty = int(i["quantity"])

            if qty > available:
                return jsonify({
                    "error": f"Not enough stock (Available: {available})"
                }), 400

        # ======================
        # 2. CREATE SALE
        # ======================
        total = sum(float(i["subtotal"]) for i in items)

        cursor.execute("""
            INSERT INTO sales (total_amount, user_id, seller_name, date, customer_name)
            VALUES (%s, %s, %s, NOW(), %s)
        """, (total, user_id, seller_name, customer_name))

        sale_id = cursor.lastrowid

        # ======================
        # 3. PROCESS ITEMS
        # ======================
        for i in items:

            item_id = i["item_id"]
            qty = int(i["quantity"])

            cursor.execute("""
                INSERT INTO sale_items (sale_id, item_id, quantity, price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """, (sale_id, item_id, qty, i["price"], i["subtotal"]))

            # reduce stock
            cursor.execute("""
                UPDATE items
                SET quantity = quantity - %s
                WHERE id = %s
            """, (qty, item_id))

            # mark out of stock
            cursor.execute("""
                UPDATE items
                SET status = 'out_of_stock'
                WHERE id = %s AND quantity <= 0
            """, (item_id,))

        mysql.connection.commit()

        return jsonify({
            "message": "Bill created successfully",
            "sale_id": sale_id
        })

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()


# =====================
# PRINT BILL
# =====================
@app.route("/print_bill/<int:sale_id>")
def print_bill(sale_id):

    cursor = mysql.connection.cursor()

    cursor.execute("""
    SELECT 
        s.bill_id,
        s.total_amount,
        s.date,
        s.customer_name,
        s.seller_name
    FROM sales s
    WHERE s.bill_id = %s
""", (sale_id,))

    sale = cursor.fetchone()

    cursor.execute("""
        SELECT i.item_name, si.quantity, si.price, si.subtotal
        FROM sale_items si
        JOIN items i ON i.id=si.item_id
        WHERE si.sale_id=%s
    """, (sale_id,))

    items = cursor.fetchall()

    cursor.close()

    return render_template("print_bill.html", sale=sale, items=items)


# =====================
# REPORTS
# =====================
@app.route('/reports', methods=['GET'])
def reports():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    role = session.get('role')

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    search = request.args.get("search")
    page = int(request.args.get("page", 1))
    per_page = 10
    offset = (page - 1) * per_page

    cursor = mysql.connection.cursor()

    base_query = """
        FROM sales s
        JOIN sale_items si ON s.bill_id = si.sale_id
        JOIN items i ON i.id = si.item_id
        WHERE 1=1
    """

    params = []

    # SEARCH SAFE
    if search:
        search = search.strip()
        search_like = "%" + search + "%"

        base_query += """
        AND (
            s.bill_id = %s OR
            s.customer_name LIKE %s OR
            s.seller_name LIKE %s OR
            i.item_name LIKE %s
        )
        """
        params.extend([search, search_like, search_like, search_like])

    # DATE FILTER SAFE
    if start_date and end_date:
        base_query += " AND s.date BETWEEN %s AND %s"
        params.extend([
            start_date + " 00:00:00",
            end_date + " 23:59:59"
        ])

    # TOTAL (FULL DATA)
    cursor.execute("SELECT SUM(s.total_amount) " + base_query, params)
    total = cursor.fetchone()[0] or 0

    # PAGINATED DATA
    query = """
        SELECT 
            s.bill_id,
            i.item_name,
            si.quantity,
            si.price,
            s.total_amount,
            s.customer_name,
            s.seller_name,
            s.date
    """ + base_query + """
        ORDER BY s.date DESC
        LIMIT %s OFFSET %s
    """

    cursor.execute(query, params + [per_page, offset])
    sales = cursor.fetchall()

    cursor.close()

    return render_template(
        "reports.html",
        sales=sales,
        total=total,
        start_date=start_date,
        end_date=end_date,
        search=search,
        page=page
    )

# =====================
# LOGOUT
# =====================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# =====================
# RUN
# =====================
if __name__ == "__main__":
    app.run(debug=True)
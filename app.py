from flask import Flask, render_template, request, redirect, jsonify
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

app = Flask(__name__)

# ================== Google Auth ==================
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name(
    "service_account.json", scope)

client = gspread.authorize(creds)

products_sheet = client.open("Kavala_Products").sheet1
sales_sheet = client.open("Kavala_Sales").sheet1

# ================== Home ==================
@app.route("/")
def index():
    products = products_sheet.get_all_records()
    return render_template("index.html", products=products)

# ================== Add Product ==================
@app.route("/add", methods=["POST"])
def add():
    pid = request.form["id"]
    name = request.form["name"]
    price = request.form["price"]
    stock = request.form["stock"]

    products_sheet.append_row([pid, name, price, stock])
    return redirect("/")

# ================== Get Product ==================
@app.route("/get_product/<pid>")
def get_product(pid):
    cell = products_sheet.find(pid)

    if not cell:
        return jsonify({"found": False})

    row = cell.row
    name = products_sheet.cell(row, 2).value
    price = products_sheet.cell(row, 3).value

    return jsonify({"found": True, "name": name, "price": price})

# ================== Sell ==================
@app.route("/sell", methods=["POST"])
def sell():
    customer_name = request.form["customer_name"]
    customer_phone = request.form["customer_phone"]
    pid = request.form["id"]
    qty = int(request.form["quantity"])

    cell = products_sheet.find(pid)
    if not cell:
        return "Product Not Found"

    row = cell.row
    name = products_sheet.cell(row, 2).value
    price = float(products_sheet.cell(row, 3).value)
    stock = int(products_sheet.cell(row, 4).value)

    if qty > stock:
        return "Not enough stock"

    total = price * qty
    time = datetime.now().strftime("%Y-%m-%d %H:%M")

    # update stock
    products_sheet.update_cell(row, 4, stock - qty)

    # save sale
    sales_sheet.append_row([
        customer_name,
        customer_phone,
        pid,
        name,
        price,
        qty,
        total,
        time
    ])

    return redirect("/")

# ================== Delete ==================
@app.route("/delete", methods=["POST"])
def delete():
    pid = request.form["id"]

    cell = products_sheet.find(pid)
    if cell:
        products_sheet.delete_rows(cell.row)

    return redirect("/")

# ================== Run ==================
if __name__ == "__main__":
    app.run(debug=True)

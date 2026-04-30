from flask import *
import pymysql
import os
from flask_cors import CORS
import requests
import datetime
import base64
import json
from requests.auth import HTTPBasicAuth
from werkzeug.security import generate_password_hash, check_password_hash


# INITIALIZE FLASK

app = Flask(__name__)
CORS(app)

if not os.path.exists("static/images"):
    os.makedirs("static/images")
app.config["UPLOAD_FOLDER"] = "static/images"



# AUTH ROUTES


# SIGNUP
@app.route("/api/signup", methods=["POST"])
def signup():
    full_name = request.form["full_name"]
    email = request.form["email"]
    password = request.form["password"]
    phone = request.form["phone"]
    role = request.form["role"]
    location = request.form.get("location", None)

    hashed_password = generate_password_hash(password)

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select * from users where email=%s", (email,))
    if cursor.rowcount > 0:
        return jsonify({"message": "Email already registered"})

    cursor.execute("select * from users where phone=%s", (phone,))
    if cursor.rowcount > 0:
        return jsonify({"message": "Phone number already registered"})

    sql = "insert into users(full_name, email, password, phone, role, location) values(%s,%s,%s,%s,%s,%s)"
    data = (full_name, email, hashed_password, phone, role, location)
    cursor.execute(sql, data)
    connection.commit()

    return jsonify({"message": "Account created successfully, welcome to ShambaSmart!"})


# SIGNIN
@app.route("/api/signin", methods=["POST"])
def signin():
    email = request.form["email"]
    password = request.form["password"]

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select * from users where email=%s", (email,))

    if cursor.rowcount == 0:
        return jsonify({"message": "Login Failed! Email not found"})

    user = cursor.fetchone()

    if not check_password_hash(user["password"], password):
        return jsonify({"message": "Login Failed! Wrong password"})

    user.pop("password", None)
    return jsonify({"message": "Login Successful!", "user": user})



# FARM ROUTES


# CREATE FARM
@app.route("/api/add_farm", methods=["POST"])
def add_farm():
    owner_id = request.form["owner_id"]
    name = request.form["name"]
    description = request.form.get("description", None)
    county = request.form.get("county", None)
    location = request.form.get("location", None)
    size_acres = request.form.get("size_acres", None)

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    sql = "insert into farms(owner_id, name, description, county, location, size_acres) values(%s,%s,%s,%s,%s,%s)"
    data = (owner_id, name, description, county, location, size_acres)
    cursor.execute(sql, data)
    connection.commit()

    return jsonify({"message": "Farm created successfully!"})


# GET ALL FARMS
@app.route("/api/get_farms", methods=["GET"])
def get_farms():
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from farms where is_active=1")
    farms = cursor.fetchall()
    return jsonify(farms)


# GET ONE FARM
@app.route("/api/get_farm/<int:farm_id>", methods=["GET"])
def get_farm(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from farms where id=%s", (farm_id,))
    farm = cursor.fetchone()
    if not farm:
        return jsonify({"message": "Farm not found"})
    return jsonify(farm)


# GET FARMS BY OWNER
@app.route("/api/get_my_farms/<int:owner_id>", methods=["GET"])
def get_my_farms(owner_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from farms where owner_id=%s and is_active=1", (owner_id,))
    farms = cursor.fetchall()
    return jsonify(farms)



# FARM WORKERS ROUTES


# ADD WORKER TO FARM
@app.route("/api/add_farm_worker", methods=["POST"])
def add_farm_worker():
    farm_id = request.form["farm_id"]
    worker_id = request.form["worker_id"]
    role_title = request.form.get("role_title", None)
    salary = request.form.get("salary", None)
    pay_period = request.form.get("pay_period", "monthly")

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select * from farm_workers where farm_id=%s and worker_id=%s", (farm_id, worker_id))
    if cursor.rowcount > 0:
        return jsonify({"message": "Worker is already assigned to this farm"})

    sql = "insert into farm_workers(farm_id, worker_id, role_title, salary, pay_period) values(%s,%s,%s,%s,%s)"
    data = (farm_id, worker_id, role_title, salary, pay_period)
    cursor.execute(sql, data)
    connection.commit()

    return jsonify({"message": "Worker added to farm successfully!"})


# GET ALL WORKERS ON A FARM
@app.route("/api/get_farm_workers/<int:farm_id>", methods=["GET"])
def get_farm_workers(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    sql = """
        select fw.id, fw.role_title, fw.salary, fw.pay_period, fw.joined_at, fw.is_active,
               u.full_name, u.email, u.phone
        from farm_workers fw
        join users u on fw.worker_id = u.id
        where fw.farm_id=%s and fw.is_active=1
    """
    cursor.execute(sql, (farm_id,))
    workers = cursor.fetchall()
    return jsonify(workers)


# REMOVE WORKER FROM FARM
@app.route("/api/remove_farm_worker", methods=["POST"])
def remove_farm_worker():
    farm_id = request.form["farm_id"]
    worker_id = request.form["worker_id"]

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    cursor.execute("update farm_workers set is_active=0 where farm_id=%s and worker_id=%s", (farm_id, worker_id))
    connection.commit()

    return jsonify({"message": "Worker removed from farm"})



# CROPS ROUTES


# ADD CROP
@app.route("/api/add_crop", methods=["POST"])
def add_crop():
    farm_id = request.form["farm_id"]
    added_by = request.form["added_by"]
    name = request.form["name"]
    variety = request.form.get("variety", None)
    plot_name = request.form.get("plot_name", None)
    planted_date = request.form.get("planted_date", None)
    expected_harvest_date = request.form.get("expected_harvest_date", None)
    notes = request.form.get("notes", None)

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    sql = "insert into crops(farm_id, added_by, name, variety, plot_name, planted_date, expected_harvest_date, notes) values(%s,%s,%s,%s,%s,%s,%s,%s)"
    data = (farm_id, added_by, name, variety, plot_name, planted_date, expected_harvest_date, notes)
    cursor.execute(sql, data)
    connection.commit()

    return jsonify({"message": "Crop added successfully!"})


# GET ALL CROPS FOR A FARM
@app.route("/api/get_crops/<int:farm_id>", methods=["GET"])
def get_crops(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from crops where farm_id=%s order by created_at desc", (farm_id,))
    crops = cursor.fetchall()
    return jsonify(crops)


# GET ONE CROP
@app.route("/api/get_crop/<int:crop_id>", methods=["GET"])
def get_crop(crop_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from crops where id=%s", (crop_id,))
    crop = cursor.fetchone()
    if not crop:
        return jsonify({"message": "Crop not found"})
    return jsonify(crop)


# UPDATE CROP STATUS
@app.route("/api/update_crop_status", methods=["POST"])
def update_crop_status():
    crop_id = request.form["crop_id"]
    status = request.form["status"]
    actual_harvest_date = request.form.get("actual_harvest_date", None)

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    cursor.execute("update crops set status=%s, actual_harvest_date=%s where id=%s", (status, actual_harvest_date, crop_id))
    connection.commit()

    return jsonify({"message": f"Crop status updated to {status}"})



# FARM COSTS ROUTES


# ADD COST
@app.route("/api/add_cost", methods=["POST"])
def add_cost():
    farm_id = request.form["farm_id"]
    recorded_by = request.form["recorded_by"]
    category = request.form["category"]
    amount = request.form["amount"]
    currency = request.form.get("currency", "KES")
    description = request.form.get("description", None)
    cost_date = request.form["cost_date"]

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    sql = "insert into farm_costs(farm_id, recorded_by, category, amount, currency, description, cost_date) values(%s,%s,%s,%s,%s,%s,%s)"
    data = (farm_id, recorded_by, category, amount, currency, description, cost_date)
    cursor.execute(sql, data)
    connection.commit()

    return jsonify({"message": "Cost recorded successfully!"})


# GET ALL COSTS FOR A FARM
@app.route("/api/get_costs/<int:farm_id>", methods=["GET"])
def get_costs(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from farm_costs where farm_id=%s order by cost_date desc", (farm_id,))
    costs = cursor.fetchall()
    return jsonify(costs)


# GET COST SUMMARY BY CATEGORY
@app.route("/api/cost_summary/<int:farm_id>", methods=["GET"])
def cost_summary(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    sql = """
        select category, sum(amount) as total
        from farm_costs
        where farm_id=%s
        group by category
        order by total desc
    """
    cursor.execute(sql, (farm_id,))
    summary = cursor.fetchall()
    return jsonify(summary)



# PRODUCTS ROUTES


# ADD PRODUCT
@app.route("/api/add_product", methods=["POST"])
def add_product():
    farm_id = request.form["farm_id"]
    listed_by = request.form["listed_by"]
    name = request.form["name"]
    description = request.form.get("description", None)
    category = request.form.get("category", None)
    price_per_unit = request.form["price_per_unit"]
    unit = request.form["unit"]
    quantity_available = request.form["quantity_available"]
    crop_id = request.form.get("crop_id", None)
    product_photo = request.files.get("product_photo", None)

    filename = None
    if product_photo:
        filename = product_photo.filename
        product_photo.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    sql = "insert into products(farm_id, crop_id, listed_by, name, description, category, price_per_unit, unit, quantity_available, photo_url) values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
    data = (farm_id, crop_id, listed_by, name, description, category, price_per_unit, unit, quantity_available, filename)
    cursor.execute(sql, data)
    connection.commit()

    return jsonify({"message": "Product listed successfully!"})


# GET ALL PRODUCTS - MARKETPLACE
@app.route("/api/get_products", methods=["GET"])
def get_products():
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    sql = """
        select p.*, f.name as farm_name, f.county
        from products p
        join farms f on p.farm_id = f.id
        where p.is_available=1 and p.quantity_available > 0
        order by p.created_at desc
    """
    cursor.execute(sql)
    products = cursor.fetchall()
    return jsonify(products)


# GET PRODUCTS BY FARM
@app.route("/api/get_farm_products/<int:farm_id>", methods=["GET"])
def get_farm_products(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from products where farm_id=%s order by created_at desc", (farm_id,))
    products = cursor.fetchall()
    return jsonify(products)


# UPDATE PRODUCT
@app.route("/api/update_product", methods=["POST"])
def update_product():
    product_id = request.form["product_id"]
    quantity_available = request.form["quantity_available"]
    price_per_unit = request.form.get("price_per_unit", None)

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    if price_per_unit:
        cursor.execute("update products set quantity_available=%s, price_per_unit=%s where id=%s", (quantity_available, price_per_unit, product_id))
    else:
        cursor.execute("update products set quantity_available=%s where id=%s", (quantity_available, product_id))

    connection.commit()
    return jsonify({"message": "Product updated successfully!"})



# ORDERS ROUTES


# PLACE ORDER
@app.route("/api/place_order", methods=["POST"])
def place_order():
    buyer_id = request.form["buyer_id"]
    farm_id = request.form["farm_id"]
    delivery_address = request.form.get("delivery_address", None)
    notes = request.form.get("notes", None)
    items = json.loads(request.form["items"])

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    total_amount = 0
    order_items_data = []

    for item in items:
        cursor.execute("select price_per_unit, quantity_available from products where id=%s", (item["product_id"],))
        product = cursor.fetchone()

        if not product:
            return jsonify({"message": f"Product {item['product_id']} not found"})

        if float(product["quantity_available"]) < float(item["quantity"]):
            return jsonify({"message": f"Not enough stock for product {item['product_id']}"})

        unit_price = float(product["price_per_unit"])
        quantity = float(item["quantity"])
        subtotal = unit_price * quantity
        total_amount += subtotal
        order_items_data.append((item["product_id"], quantity, unit_price, subtotal))

    sql = "insert into orders(buyer_id, farm_id, total_amount, delivery_address, notes) values(%s,%s,%s,%s,%s)"
    cursor.execute(sql, (buyer_id, farm_id, total_amount, delivery_address, notes))
    connection.commit()
    order_id = cursor.lastrowid

    for item_data in order_items_data:
        cursor.execute("insert into order_items(order_id, product_id, quantity, unit_price, subtotal) values(%s,%s,%s,%s,%s)", (order_id, item_data[0], item_data[1], item_data[2], item_data[3]))
        cursor.execute("update products set quantity_available = quantity_available - %s where id=%s", (item_data[1], item_data[0]))

    connection.commit()

    return jsonify({"message": "Order placed successfully!", "order_id": order_id, "total": total_amount})


# GET ORDERS FOR A BUYER
@app.route("/api/get_my_orders/<int:buyer_id>", methods=["GET"])
def get_my_orders(buyer_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    sql = """
        select o.*, f.name as farm_name
        from orders o
        join farms f on o.farm_id = f.id
        where o.buyer_id=%s
        order by o.created_at desc
    """
    cursor.execute(sql, (buyer_id,))
    orders = cursor.fetchall()
    return jsonify(orders)


# GET ORDERS FOR A FARM
@app.route("/api/get_farm_orders/<int:farm_id>", methods=["GET"])
def get_farm_orders(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    sql = """
        select o.*, u.full_name as buyer_name, u.phone as buyer_phone
        from orders o
        join users u on o.buyer_id = u.id
        where o.farm_id=%s
        order by o.created_at desc
    """
    cursor.execute(sql, (farm_id,))
    orders = cursor.fetchall()
    return jsonify(orders)


# GET ORDER ITEMS
@app.route("/api/get_order_items/<int:order_id>", methods=["GET"])
def get_order_items(order_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    sql = """
        select oi.*, p.name as product_name, p.unit, p.photo_url
        from order_items oi
        join products p on oi.product_id = p.id
        where oi.order_id=%s
    """
    cursor.execute(sql, (order_id,))
    items = cursor.fetchall()
    return jsonify(items)


# UPDATE ORDER STATUS
@app.route("/api/update_order_status", methods=["POST"])
def update_order_status():
    order_id = request.form["order_id"]
    status = request.form["status"]

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    cursor.execute("update orders set status=%s where id=%s", (status, order_id))
    connection.commit()

    return jsonify({"message": f"Order status updated to {status}"})



# PEST REPORTS ROUTES

# SUBMIT PEST REPORT
@app.route("/api/report_pest", methods=["POST"])
def report_pest():
    farm_id = request.form["farm_id"]
    reported_by = request.form["reported_by"]
    crop_id = request.form.get("crop_id", None)
    photo = request.files["photo"]

    filename = photo.filename
    photo.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
    photo_url = f"static/images/{filename}"

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    sql = "insert into pest_reports(farm_id, crop_id, reported_by, photo_url) values(%s,%s,%s,%s)"
    cursor.execute(sql, (farm_id, crop_id, reported_by, photo_url))
    connection.commit()
    report_id = cursor.lastrowid

    return jsonify({"message": "Pest report submitted! AI is analysing your photo.", "report_id": report_id, "photo_url": photo_url})


# SAVE AI DIAGNOSIS
@app.route("/api/save_diagnosis", methods=["POST"])
def save_diagnosis():
    report_id = request.form["report_id"]
    ai_diagnosis = request.form["ai_diagnosis"]
    ai_confidence_score = request.form["ai_confidence_score"]
    ai_treatment_suggestion = request.form["ai_treatment_suggestion"]

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    sql = "update pest_reports set ai_diagnosis=%s, ai_confidence_score=%s, ai_treatment_suggestion=%s where id=%s"
    cursor.execute(sql, (ai_diagnosis, ai_confidence_score, ai_treatment_suggestion, report_id))
    connection.commit()

    return jsonify({"message": "Diagnosis saved!"})


# MARK PEST AS RESOLVED
@app.route("/api/resolve_pest", methods=["POST"])
def resolve_pest():
    report_id = request.form["report_id"]

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()

    cursor.execute("update pest_reports set is_resolved=1 where id=%s", (report_id,))
    connection.commit()

    return jsonify({"message": "Pest marked as resolved!"})


# GET PEST REPORTS FOR A FARM
@app.route("/api/get_pest_reports/<int:farm_id>", methods=["GET"])
def get_pest_reports(farm_id):
    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select * from pest_reports where farm_id=%s order by created_at desc", (farm_id,))
    reports = cursor.fetchall()
    return jsonify(reports)



# MPESA ROUTES


# TRIGGER MPESA PAYMENT
@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    amount = request.form['amount']
    phone = request.form['phone']
    order_id = request.form['order_id']
    payer_id = request.form['payer_id']

    consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
    consumer_secret = "amFbAoUByPV2rM5A"
    api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
    access_token = "Bearer " + r.json()['access_token']

    timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
    passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
    business_short_code = "174379"
    raw = business_short_code + passkey + timestamp
    password = base64.b64encode(raw.encode()).decode('utf-8')

    payload = {
        "BusinessShortCode": "174379",
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone,
        "PartyB": "174379",
        "PhoneNumber": phone,
        "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
        "AccountReference": f"ShambaSmart-Order-{order_id}",
        "TransactionDesc": f"Payment for Order {order_id}"
    }

    headers = {"Authorization": access_token, "Content-Type": "application/json"}
    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
    requests.post(url, json=payload, headers=headers)

    connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
    cursor = connection.cursor()
    cursor.execute("insert into payments(order_id, payer_id, phone_number, amount, status) values(%s,%s,%s,%s,'pending')", (order_id, payer_id, phone, amount))
    connection.commit()

    return jsonify({"message": "Please complete payment on your phone. We will process your order once confirmed."})


# MPESA CALLBACK
@app.route('/api/mpesa_callback', methods=['POST'])
def mpesa_callback():
    data = request.get_json()

    try:
        result_code = data['Body']['stkCallback']['ResultCode']
        items = data['Body']['stkCallback']['CallbackMetadata']['Item']

        mpesa_receipt = None
        for item in items:
            if item['Name'] == 'MpesaReceiptNumber':
                mpesa_receipt = item['Value']

        if result_code == 0:
            connection = pymysql.connect(host="mysql-ryxn.alwaysdata.net", user="ryxn", password="modcom1234.", database="ryxn_sokogarden")
            cursor = connection.cursor()
            cursor.execute("update payments set status='success', mpesa_receipt_number=%s, paid_at=NOW() where status='pending' order by id desc limit 1", (mpesa_receipt,))
            connection.commit()

        return jsonify({"message": "Callback received"})

    except Exception as e:
        return jsonify({"message": "Callback processing failed", "error": str(e)})


# RUN APP

# if __name__ == "__main__":
    # app.run(debug=True)

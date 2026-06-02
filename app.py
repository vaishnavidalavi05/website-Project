from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "akshata_catering_secret"

# ---------------- MENU DATA ---------------- #

MENU_ITEMS = {
    "Starters": {
        "Veg": [
            {"name": "Veg Manchurian", "price": 120, "image": "veg_manchurian.jpg"},
            {"name": "Paneer Tikka", "price": 180, "image": "paneer_tikka.jpg"},
            {"name": "Spring Roll", "price": 100, "image": "spring_roll.jpg"},
            {"name": "Gobi 65", "price": 110, "image": "gobi65.jpg"},
            {"name": "Veg Cutlet", "price": 90, "image": "veg_cutlet.jpg"}
        ],
        "NonVeg": [
            {"name": "Chicken 65", "price": 200, "image": "chicken65.jpg"},
            {"name": "Chicken Lollipop", "price": 220, "image": "lollipop.jpg"},
            {"name": "Fish Fry", "price": 250, "image": "fish_fry.jpg"},
            {"name": "Mutton Kebab", "price": 300, "image": "mutton_kebab.jpg"},
            {"name": "Prawn Fry", "price": 280, "image": "prawn_fry.jpg"}
        ]
    },

    "Main Course": {
        "Veg": [
            {"name": "Veg Biryani", "price": 150, "image": "veg_biryani.jpg"},
            {"name": "Paneer Butter Masala", "price": 200, "image": "paneer_butter.jpg"},
            {"name": "Dal Tadka", "price": 130, "image": "dal_tadka.jpg"},
            {"name": "Mix Veg", "price": 140, "image": "mix_veg.jpg"},
            {"name": "Veg Korma", "price": 160, "image": "veg_korma.jpg"}
        ],
        "NonVeg": [
            {"name": "Chicken Biryani", "price": 220, "image": "chicken_biryani.jpg"},
            {"name": "Butter Chicken", "price": 260, "image": "butter_chicken.jpg"},
            {"name": "Egg Curry", "price": 150, "image": "egg_curry.jpg"},
            {"name": "Fish Curry", "price": 240, "image": "fish_curry.jpg"},
            {"name": "Mutton Curry", "price": 300, "image": "mutton_curry.jpg"}
        ]
    },

    "Roti": {
        "Veg": [
            {"name": "Roti", "price": 15, "image": "roti.jpg"},
            {"name": "Butter Roti", "price": 20, "image": "butter_roti.jpg"},
            {"name": "Chapati", "price": 15, "image": "chapati.jpg"},
            {"name": "Naan", "price": 25, "image": "naan.jpg"},
            {"name": "Butter Naan", "price": 30, "image": "butter_naan.jpg"}
        ]
    },

    "Dessert": {
        "Veg": [
            {"name": "Gulab Jamun", "price": 60, "image": "gulab_jamun.jpg"},
            {"name": "Rasgulla", "price": 60, "image": "rasgulla.jpg"},
            {"name": "Ice Cream", "price": 80, "image": "ice_cream.jpg"},
            {"name": "Fruit Salad", "price": 70, "image": "fruit_salad.jpg"},
            {"name": "Kheer", "price": 90, "image": "kheer.jpg"}
        ]
    }
}

# ---------------- DATABASE ---------------- #

def init_db():

    conn = sqlite3.connect("orders.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        subtotal REAL,
        gst REAL,
        discount REAL,
        total REAL
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN ---------------- #

@app.route("/", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]

        session["user"] = username
        session["cart"] = []

        return redirect(url_for("menu"))

    return render_template("login.html")

# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- MENU ---------------- #

@app.route("/menu")
def menu():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("menu.html", menu=MENU_ITEMS)

# ---------------- ADD TO CART ---------------- #

@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():

    name = request.form["name"]
    price = int(request.form["price"])
    qty = int(request.form["qty"])

    cart = session.get("cart", [])

    found = False

    for item in cart:
        if item["name"] == name:
            item["qty"] += qty
            found = True
            break

    if not found:
        cart.append({
            "name": name,
            "price": price,
            "qty": qty
        })

    session["cart"] = cart

    return redirect(url_for("menu"))

# ---------------- CART ---------------- #

@app.route("/cart")
def cart():

    cart = session.get("cart", [])

    subtotal = sum(i["price"] * i["qty"] for i in cart)
    gst = round(subtotal * 0.05, 2)
    discount = 50 if subtotal >= 500 else 0
    total = subtotal + gst - discount

    return render_template(
        "cart.html",
        cart=cart,
        subtotal=subtotal,
        gst=gst,
        discount=discount,
        total=total
    )

# ---------------- UPDATE CART ---------------- #

@app.route("/update_cart", methods=["POST"])
def update_cart():

    name = request.form["name"]
    qty = int(request.form["qty"])

    cart = session.get("cart", [])

    for item in cart:

        if item["name"] == name:

            if qty <= 0:
                cart.remove(item)
            else:
                item["qty"] = qty

            break

    session["cart"] = cart

    return redirect(url_for("cart"))

# ---------------- CUSTOMER PAGE ---------------- #

@app.route("/customer", methods=["GET","POST"])
def customer():

    if request.method == "POST":

        session["customer"] = request.form["customer"]
        session["phone"] = request.form["phone"]

        return redirect(url_for("receipt"))

    return render_template("customer.html")

# ---------------- RECEIPT ---------------- #

@app.route("/receipt")
def receipt():
    cart = session.get("cart", [])

    subtotal = sum(item["price"] * item["qty"] for item in cart)
    gst = subtotal * 0.05
    discount = 50 if subtotal >= 500 else 0
    total = subtotal + gst - discount

    return render_template("receipt.html",
                           cart=cart,
                           subtotal=subtotal,
                           gst=gst,
                           discount=discount,
                           total=total)


  

    # ---------------- ORDER SUCCESS ---------------- #

@app.route("/order_success")
def order_success():

    cart = session.get("cart", [])
    customer = session.get("customer")
    phone = session.get("phone")

    subtotal = sum(item["price"] * item["qty"] for item in cart)
    gst = subtotal * 0.05
    discount = 50 if subtotal >= 500 else 0
    total = subtotal + gst - discount

    # Save for display
    session["last_order"] = cart
    session["last_total"] = total

    # Clear cart AFTER saving
    session["cart"] = []

    return render_template(
        "order_success.html",
        customer=customer,
        phone=phone,
        cart=cart,
        total=total
    )

@app.route("/order_confirmation")
def order_confirmation():

    cart = session.get("cart", [])
    customer = session.get("customer")
    phone = session.get("phone")

    subtotal = sum(item["price"] * item["qty"] for item in cart)
    gst = subtotal * 0.05
    discount = 50 if subtotal >= 500 else 0
    total = subtotal + gst - discount

    return render_template(
        "order_confirmation.html",
        customer=customer,
        phone=phone,
        cart=cart,
        total=total
    )




    cart = session.get("cart", [])
    customer = session.get("customer")
    phone = session.get("phone")

    subtotal = sum(item["price"] * item["qty"] for item in cart)
    gst = subtotal * 0.05
    discount = 50 if subtotal >= 500 else 0
    total = subtotal + gst - discount

    # Save final order
    session["last_order"] = cart
    session["last_total"] = total

    # Clear cart AFTER success
    session["cart"] = []

    return render_template("order_success.html",
                           customer=customer,
                           phone=phone,
                           cart=cart,
                           total=total)
# ---------------- RUN SERVER ---------------- #

if __name__ == "__main__":
    app.run(debug=True)

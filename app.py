from flask import Flask, jsonify, request, render_template, redirect, url_for
from models import db, Menu, Order, OrderItem

app = Flask(__name__)

# ---------- CONFIG ----------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ---------- INITIAL DATABASE SETUP ----------
def init_db():
    with app.app_context():
        db.create_all()
        if not Menu.query.first():
            db.session.add_all([
                Menu(name="Margherita Pizza", price=250),
                Menu(name="Veg Burger", price=150),
                Menu(name="Pasta Alfredo", price=200),
                Menu(name="Coke", price=50)
            ])
            db.session.commit()

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/delete_order/<int:order_id>', methods=['POST'])
def delete_order(order_id):
    order = Order.query.get(order_id)
    if order:
        # Delete all items first (optional, if cascade not set)
        for item in order.items:
            db.session.delete(item)
        db.session.delete(order)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/order_page')
def order_page():
    menu = Menu.query.all()
    return render_template('order.html', menu=menu)


@app.route('/menu', methods=['GET'])
def get_menu():
    items = Menu.query.all()
    return jsonify([{
        "item_id": i.item_id,
        "name": i.name,
        "price": i.price
    } for i in items])

@app.route('/order', methods=['POST'])
def add_order():
    data = request.json
    items = data['items']

    total_price = sum(
        Menu.query.get(i['item_id']).price * i['quantity']
        for i in items
    )

    # Create order with default status "pending"
    order = Order(table_number=data['table_number'], total_price=total_price)
    db.session.add(order)
    db.session.commit()

    # Add ordered items
    for i in items:
        order_item = OrderItem(order_id=order.order_id, item_id=i['item_id'], quantity=i['quantity'])
        db.session.add(order_item)
    db.session.commit()

    return jsonify({"order_id": order.order_id, "total_price": total_price, "status": order.status})

# ---------- DASHBOARD & KITCHEN VIEWS ----------
@app.route('/dashboard')
def dashboard():
    orders = Order.query.order_by(Order.order_id.desc()).all()
    return render_template('dashboard.html', orders=orders)

@app.route('/kitchen')
def kitchen():
    orders = Order.query.order_by(Order.order_id.desc()).all()
    return render_template('kitchen.html', orders=orders)

# ---------- UPDATE ORDER STATUS ----------
@app.route('/update_status/<int:order_id>', methods=['POST'])
def update_status(order_id):
    order = Order.query.get(order_id)
    if order:
        order.status = 'ready'
        db.session.commit()
    return redirect(url_for('kitchen'))

# ---------- MAIN ----------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)

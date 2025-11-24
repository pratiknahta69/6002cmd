from decimal import Decimal
from flask import Blueprint, redirect, url_for, flash, render_template
from flask_login import login_required, current_user
from . import db
from .models import Product, Order, OrderItem

order_bp = Blueprint("order", __name__)

@order_bp.route("/buy/<int:product_id>", methods=["POST"])
@login_required
def buy(product_id):
    product = Product.query.get_or_404(product_id)
    if product.stock <= 0:
        flash("Out of stock.", "danger")
        return redirect(url_for("shop.product_detail", product_id=product_id))

    price = Decimal(product.price)
    order = Order(customer_id=current_user.id, total_amount=price)
    db.session.add(order)
    db.session.flush()  # get order.id

    item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        quantity=1,
        unit_price=price,
    )
    product.stock -= 1
    db.session.add(item)
    db.session.commit()
    flash("Purchase completed (mock).", "success")
    return redirect(url_for("order.history"))

@order_bp.route("/history")
@login_required
def history():
    orders = Order.query.filter_by(customer_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("order_history.html", orders=orders)

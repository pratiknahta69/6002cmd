from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from . import db
from .models import Product, OrderItem, Order
from .security import role_required

seller_bp = Blueprint("seller", __name__)

@seller_bp.route("/dashboard")
@login_required
@role_required("seller")
def dashboard():
    products = Product.query.filter_by(seller_id=current_user.id).all()
    return render_template("seller_dashboard.html", products=products)

@seller_bp.route("/product/new", methods=["GET", "POST"])
@login_required
@role_required("seller")
def create_product():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        price = request.form.get("price", "0")
        stock = request.form.get("stock", "0")
        if not title or not description:
            flash("Title and description required.", "danger")
            return redirect(url_for("seller.create_product"))
        product = Product(
            title=title,
            description=description,
            price=price,
            stock=stock,
            seller_id=current_user.id,
        )
        db.session.add(product)
        db.session.commit()
        flash("Product created.", "success")
        return redirect(url_for("seller.dashboard"))
    return render_template("seller_product_form.html")

@seller_bp.route("/product/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("seller")
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    if product.seller_id != current_user.id:
        flash("You cannot edit this product.", "danger")
        return redirect(url_for("seller.dashboard"))
    if request.method == "POST":
        product.title = request.form["title"]
        product.description = request.form["description"]
        product.price = request.form.get("price", product.price)
        product.stock = request.form.get("stock", product.stock)
        db.session.commit()
        flash("Product updated.", "success")
        return redirect(url_for("seller.dashboard"))
    return render_template("seller_product_form.html", product=product)

@seller_bp.route("/transactions")
@login_required
@role_required("seller")
def transactions():
    # Simple view: join orders and order_items for this seller's products
    items = (
        db.session.query(OrderItem, Order, Product)
        .join(Order, OrderItem.order_id == Order.id)
        .join(Product, OrderItem.product_id == Product.id)
        .filter(Product.seller_id == current_user.id)
        .all()
    )
    return render_template("seller_transactions.html", items=items)

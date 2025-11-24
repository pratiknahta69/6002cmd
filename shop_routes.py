from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Product, Review
from . import db
from .security import sanitise_review_html, save_review_image

shop_bp = Blueprint("shop", __name__)

@shop_bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    query = Product.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Product.title.ilike(like)) | (Product.description.ilike(like))
        )
    products = query.all()
    return render_template("product_list.html", products=products, search_term=q)

@shop_bp.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    reviews = Review.query.filter_by(product_id=product.id).order_by(Review.created_at.desc()).all()
    return render_template("product_detail.html", product=product, reviews=reviews)

@shop_bp.route("/product/<int:product_id>/review", methods=["POST"])
@login_required
def add_review(product_id):
    product = Product.query.get_or_404(product_id)
    rating = int(request.form.get("rating", 0))
    body_raw = request.form.get("review", "")

    if rating < 1 or rating > 5:
        flash("Rating must be between 1 and 5.", "danger")
        return redirect(url_for("shop.product_detail", product_id=product_id))
    if not body_raw.strip():
        flash("Review text is required.", "danger")
        return redirect(url_for("shop.product_detail", product_id=product_id))

    body_sanitised = sanitise_review_html(body_raw)
    image_file = request.files.get("image")
    filename = save_review_image(image_file) if image_file else None

    review = Review(
        product_id=product.id,
        user_id=current_user.id,
        rating=rating,
        body_raw=body_raw,
        body_sanitised=body_sanitised,
        image_filename=filename,
    )
    db.session.add(review)
    db.session.commit()
    flash("Review added.", "success")
    return redirect(url_for("shop.product_detail", product_id=product_id))

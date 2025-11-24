from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required
from .security import role_required
from .models import User, Product, ActivityLog
from . import db

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    users = User.query.all()
    products = Product.query.all()
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(50).all()
    return render_template("admin_dashboard.html", users=users, products=products, logs=logs)

@admin_bp.route("/user/<int:user_id>/toggle")
@login_required
@role_required("admin")
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    flash("User status updated.", "success")
    return redirect(url_for("admin.dashboard"))

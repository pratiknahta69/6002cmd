import os
from functools import wraps
import uuid
import bleach
from flask import request, redirect, url_for, abort, current_app
from flask_login import current_user
from werkzeug.utils import secure_filename
from . import db
from .models import ActivityLog

ALLOWED_TAGS = ["b", "i", "strong", "em", "ul", "ol", "li", "br"]
ALLOWED_ATTRS = {}
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.login"))
            if current_user.role not in roles:
                abort(403)
            return view_func(*args, **kwargs)
        return wrapped
    return decorator

def sanitise_review_html(raw: str) -> str:
    return bleach.clean(raw, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True)

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def save_review_image(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None
    safe_name = secure_filename(file_storage.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    upload_folder = current_app.config.get("UPLOAD_FOLDER")
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, unique_name)
    file_storage.save(file_path)
    return unique_name

def log_request():
    try:
        user_id = current_user.id if current_user.is_authenticated else None
    except Exception:
        user_id = None
    log = ActivityLog(
        user_id=user_id,
        path=request.path,
        method=request.method,
        ip_address=request.remote_addr,
        user_agent=request.headers.get("User-Agent", "")[:255],
    )
    db.session.add(log)
    db.session.commit()

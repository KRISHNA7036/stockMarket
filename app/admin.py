from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required
from . import csrf   # ✅ use the global CSRFProtect instance

from .utils import roles_required, advance_prices
from .models import User, Stock, Transaction
from .forms import UserForm, StockForm
from . import db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# ---------------- Dashboard ----------------
@admin_bp.route("/")
@login_required
@roles_required("admin")
def dashboard():
    users = User.query.count()
    stocks = Stock.query.count()
    trades = Transaction.query.count()
    recent = Transaction.query.order_by(Transaction.timestamp.desc()).limit(10).all()
    return render_template("admin/dashboard.html",
                           users=users,
                           stocks=stocks,
                           trades=trades,
                           recent=recent)

# ---------------- Advance Simulation ----------------
@admin_bp.route("/advance", methods=["POST"])
@login_required
@roles_required("admin")
@csrf.exempt   # ✅ correctly exempt this route from CSRF
def advance():
    advance_prices()
    flash("Simulation advanced.", "success")
    return redirect(url_for("admin.dashboard"))

# ---------------- Users CRUD ----------------
@admin_bp.route("/users")
@login_required
@roles_required("admin")
def users_list():
    q = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users_list.html", users=q)

@admin_bp.route("/users/create", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def users_create():
    form = UserForm()
    if form.validate_on_submit():
        u = User(
            email=form.email.data.lower(),
            username=form.username.data,
            role=form.role.data,
            approved=form.approved.data
        )
        u.set_password("changeme123")
        db.session.add(u)
        db.session.commit()
        flash("User created (password: changeme123).", "success")
        return redirect(url_for("admin.users_list"))
    return render_template("admin/users_form.html", form=form)

@admin_bp.route("/users/<int:uid>/edit", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def users_edit(uid):
    u = User.query.get_or_404(uid)
    form = UserForm(obj=u)
    if form.validate_on_submit():
        u.email = form.email.data.lower()
        u.username = form.username.data
        u.role = form.role.data
        u.approved = form.approved.data
        db.session.commit()
        flash("User updated.", "success")
        return redirect(url_for("admin.users_list"))
    return render_template("admin/users_form.html", form=form, user=u)

@admin_bp.route("/users/<int:uid>/delete", methods=["POST"])
@login_required
@roles_required("admin")
def users_delete(uid):
    u = User.query.get_or_404(uid)
    db.session.delete(u)
    db.session.commit()
    flash("User deleted.", "success")
    return redirect(url_for("admin.users_list"))

# ---------------- Stocks CRUD ----------------
@admin_bp.route("/stocks")
@login_required
@roles_required("admin")
def stocks_list():
    q = Stock.query.order_by(Stock.ticker.asc()).all()
    return render_template("admin/stocks_list.html", stocks=q)

@admin_bp.route("/stocks/create", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def stocks_create():
    form = StockForm()
    if form.validate_on_submit():
        s = Stock(**form.data)
        db.session.add(s)
        db.session.commit()
        flash("Stock created.", "success")
        return redirect(url_for("admin.stocks_list"))
    return render_template("admin/stocks_form.html", form=form)

@admin_bp.route("/stocks/<int:sid>/edit", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def stocks_edit(sid):
    s = Stock.query.get_or_404(sid)
    form = StockForm(obj=s)
    if form.validate_on_submit():
        s.ticker = form.ticker.data
        s.name = form.name.data
        s.sector = form.sector.data
        s.price = form.price.data
        s.description = form.description.data
        db.session.commit()
        flash("Stock updated.", "success")
        return redirect(url_for("admin.stocks_list"))
    return render_template("admin/stocks_form.html", form=form, stock=s)

@admin_bp.route("/stocks/<int:sid>/delete", methods=["POST"])
@login_required
@roles_required("admin")
def stocks_delete(sid):
    s = Stock.query.get_or_404(sid)
    db.session.delete(s)
    db.session.commit()
    flash("Stock deleted.", "success")
    return redirect(url_for("admin.stocks_list"))

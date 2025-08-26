from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from .models import Stock, Transaction, Comment, User
from .forms import ProfileForm, TradeForm, CommentForm
from .utils import recommend_stocks_for_user, advance_prices
from . import db

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    return render_template("index.html")

@main_bp.route("/dashboard")
@login_required
def dashboard():
    # holdings
    rows = db.session.execute(db.text("""
        SELECT s.id as stock_id, s.ticker, s.name,
               SUM(CASE WHEN t.side='buy' THEN t.quantity ELSE -t.quantity END) as qty,
               s.price
        FROM stock s
        JOIN transactions t ON t.stock_id = s.id
        WHERE t.user_id = :uid
        GROUP BY s.id, s.ticker, s.name, s.price
        HAVING qty > 0
    """), {"uid": current_user.id}).mappings().all()
    holdings = list(rows)

    txs = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.timestamp.desc()).limit(20).all()
    recs = recommend_stocks_for_user(current_user.id, topn=5)
    return render_template("user/dashboard.html", holdings=holdings, txs=txs, recs=recs)

@main_bp.route("/profile", methods=["GET","POST"]) 
@login_required
def profile():
    form = ProfileForm(username=current_user.username)
    if form.validate_on_submit():
        current_user.username = form.username.data
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("main.profile"))
    return render_template("user/profile.html", form=form)

@main_bp.route("/market")
@login_required
def market():
    advance_prices(dt_seconds=60)
    stocks = Stock.query.order_by(Stock.ticker.asc()).all()
    return render_template("market/list.html", stocks=stocks)

@main_bp.route("/stock/<int:sid>", methods=["GET","POST"]) 
@login_required
def stock_detail(sid):
    s = Stock.query.get_or_404(sid)
    trade_form = TradeForm()
    comment_form = CommentForm()
    if trade_form.submit.data and trade_form.validate_on_submit():
        side = request.args.get("side", "buy")
        qty = trade_form.quantity.data
        if side not in ("buy","sell"): side = "buy"

        # For sell, ensure enough quantity
        if side == "sell":
            qty_owned = db.session.execute(db.text("""
                SELECT COALESCE(SUM(CASE WHEN side='buy' THEN quantity ELSE -quantity END),0) as qty
                FROM transactions WHERE user_id=:uid AND stock_id=:sid
            """), {"uid": current_user.id, "sid": s.id}).scalar_one()
            if qty_owned < qty:
                flash("Not enough holdings to sell.", "danger")
                return redirect(url_for("main.stock_detail", sid=s.id))

        tx = Transaction(user_id=current_user.id, stock_id=s.id, quantity=qty, price=s.price, side=side)
        db.session.add(tx); db.session.commit()
        flash(f"Order executed: {side.upper()} {qty} {s.ticker} @ {s.price:.2f}", "success")
        return redirect(url_for("main.stock_detail", sid=s.id))

    if comment_form.submit.data and comment_form.validate_on_submit():
        c = Comment(user_id=current_user.id, stock_id=s.id, body=comment_form.body.data)
        db.session.add(c); db.session.commit()
        flash("Comment posted.", "success")
        return redirect(url_for("main.stock_detail", sid=s.id))

    comments = Comment.query.filter_by(stock_id=s.id).order_by(Comment.timestamp.desc()).all()
    return render_template("market/detail.html", s=s, trade_form=trade_form, comment_form=comment_form, comments=comments)

import math, random
from datetime import datetime, timedelta
from flask import abort
from flask_login import current_user
from functools import wraps
from .models import Stock, Transaction, User
from . import db

def roles_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return decorator

def advance_prices(dt_seconds=60):
    """Random-walk advance for all stocks."""
    now = datetime.utcnow()
    for s in Stock.query.all():
        # small drift, random noise
        drift = 0.0005
        vol = 0.02
        rand = random.gauss(0, vol)
        s.price = max(1.0, s.price * (1 + drift + rand/50.0))
        s.last_updated = now
    db.session.commit()

def user_holdings_vector(user_id):
    """Return dict: stock_id -> quantity (net) for a user."""
    holdings = {}
    txs = Transaction.query.filter_by(user_id=user_id).all()
    for t in txs:
        qty = t.quantity if t.side == 'buy' else -t.quantity
        holdings[t.stock_id] = holdings.get(t.stock_id, 0) + qty
    # remove zeros
    return {k:v for k,v in holdings.items() if v > 0}

def cosine_similarity(d1, d2):
    # d1,d2 are dicts of {id: value}
    keys = set(d1) | set(d2)
    a = [d1.get(k,0) for k in keys]
    b = [d2.get(k,0) for k in keys]
    dot = sum(x*y for x,y in zip(a,b))
    na = math.sqrt(sum(x*x for x in a))
    nb = math.sqrt(sum(y*y for y in b))
    if na==0 or nb==0:
        return 0.0
    return dot/(na*nb)

def recommend_stocks_for_user(user_id, topn=5):
    """Hybrid: sector affinity + collaborative filtering."""
    from .models import Stock, Transaction, User
    user = User.query.get(user_id)
    if not user:
        return []

    # Sector affinity
    sector_score = {}
    user_txs = Transaction.query.filter_by(user_id=user_id).all()
    owned_ids = set()
    for t in user_txs:
        if t.side == 'buy':
            owned_ids.add(t.stock_id)
            sector = t.stock.sector
            sector_score[sector] = sector_score.get(sector, 0) + t.quantity * t.price

    # Collaborative
    target_vec = user_holdings_vector(user_id)
    sim_scores = {}
    for other in User.query.filter(User.id != user_id, User.approved == True).all():
        vec = user_holdings_vector(other.id)
        sim = cosine_similarity(target_vec, vec)
        if sim <= 0: 
            continue
        # add other user's holdings weighted by similarity
        for sid, qty in vec.items():
            if sid in owned_ids:
                continue
            sim_scores[sid] = sim_scores.get(sid, 0) + sim * qty

    # Combine with sector scores
    combined = {}
    for stock in Stock.query.all():
        if stock.id in owned_ids:
            continue
        base = sim_scores.get(stock.id, 0.0)
        base += sector_score.get(stock.sector, 0.0) * 1e-4  # scale down
        combined[stock.id] = base

    ranked = sorted(combined.items(), key=lambda x: x[1], reverse=True)
    ids = [sid for sid,_ in ranked[:topn]]
    return Stock.query.filter(Stock.id.in_(ids)).all()

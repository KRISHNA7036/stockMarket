from . import db
from .models import User, Stock, Transaction
from werkzeug.security import generate_password_hash
from datetime import datetime
import random

def seed_if_empty():
    if User.query.first():
        return  # already seeded

    # Admin
    admin = User(email="admin@example.com", username="admin", role="admin", approved=True)
    admin.password_hash = generate_password_hash("admin123")
    db.session.add(admin)

    # Demo users
    u1 = User(email="alice@example.com", username="alice", approved=True)
    u1.password_hash = generate_password_hash("alice123")
    u2 = User(email="bob@example.com", username="bob", approved=True)
    u2.password_hash = generate_password_hash("bob123")
    db.session.add_all([u1, u2])

    # Stocks
    stocks = [
        Stock(ticker="TCS", name="Tata Consultancy Services", sector="IT", price=3500.0, description="Leading Indian IT services and consulting company."),
        Stock(ticker="INFY", name="Infosys", sector="IT", price=1600.0, description="Global leader in next-gen digital services and consulting."),
        Stock(ticker="RELI", name="Reliance Industries", sector="Energy", price=2900.0, description="Diversified conglomerate in energy, retail, telecom."),
        Stock(ticker="HDFB", name="HDFC Bank", sector="Banking", price=1550.0, description="Top private sector bank in India."),
        Stock(ticker="ITC", name="ITC Limited", sector="FMCG", price=440.0, description="FMCG-to-hospitality conglomerate."),
        Stock(ticker="TATA", name="Tata Motors", sector="Auto", price=980.0, description="Automobile manufacturer (cars, buses, trucks)."),
        Stock(ticker="SBIN", name="State Bank of India", sector="Banking", price=860.0, description="India's largest public sector bank."),
    ]
    db.session.add_all(stocks)
    db.session.commit()

    # Seed some random transactions for demo users to power recommendations
    users = [u1, u2]
    all_stocks = stocks
    for u in users:
        for s in random.sample(all_stocks, k=3):
            qty = random.randint(1, 10)
            tx = Transaction(user_id=u.id, stock_id=s.id, quantity=qty, price=s.price, side='buy')
            db.session.add(tx)
    db.session.commit()

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Symbol(db.Model):
    __tablename__ = "symbols"
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(64), unique=True, nullable=False)
    kind = db.Column(db.String(16), default="crypto")  # "crypto" or "stock"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Price(db.Model):
    __tablename__ = "prices"
    id = db.Column(db.Integer, primary_key=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)

    symbol = db.relationship("Symbol", backref="prices")

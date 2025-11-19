from flask import Flask, jsonify, request, render_template
from models import db, Symbol, Price
from fetcher import fetch_crypto_price_coingecko, fetch_stock_price_alpha_vantage
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///portfolio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def init_db():
    with app.app_context():
        db.create_all()

@app.route('/')
def index():
    syms = Symbol.query.all()
    portfolio = []
    for s in syms:
        latest = Price.query.filter_by(symbol_id=s.id).order_by(Price.fetched_at.desc()).first()
        portfolio.append({
            "symbol": s.symbol,
            "kind": s.kind,
            "latest_price": latest.price if latest else None,
            "fetched_at": latest.fetched_at.isoformat() if latest else None
        })
    return render_template("index.html", portfolio=portfolio)

@app.route('/add_symbol', methods=['POST'])
def add_symbol():
    data = request.get_json(force=True)
    symbol = data.get('symbol')
    kind = data.get('kind', 'crypto')
    if not symbol:
        return jsonify({"error": "symbol is required"}), 400
    existing = Symbol.query.filter_by(symbol=symbol.upper()).first()
    if existing:
        return jsonify({"message":"already exists","symbol":existing.symbol}), 200
    s = Symbol(symbol=symbol.upper(), kind=kind)
    db.session.add(s)
    db.session.commit()
    return jsonify({"message":"added","symbol":s.symbol}), 201

@app.route('/prices', methods=['GET'])
def get_prices():
    syms = Symbol.query.all()
    result = []
    for s in syms:
        latest = Price.query.filter_by(symbol_id=s.id).order_by(Price.fetched_at.desc()).first()
        result.append({
            "symbol": s.symbol,
            "kind": s.kind,
            "latest_price": latest.price if latest else None,
            "fetched_at": latest.fetched_at.isoformat() if latest else None
        })
    return jsonify(result)

@app.route('/fetch_now', methods=['POST'])
def fetch_now():
    syms = Symbol.query.all()
    fetched = []
    for s in syms:
        try:
            if s.kind == "crypto":
                price = fetch_crypto_price_coingecko(s.symbol)
            else:
                price = fetch_stock_price_alpha_vantage(s.symbol)
            p = Price(symbol_id=s.id, price=price, fetched_at=datetime.utcnow())
            db.session.add(p)
            db.session.commit()
            fetched.append({"symbol": s.symbol, "price": price})
        except Exception as e:
            fetched.append({"symbol": s.symbol, "error": str(e)})
    return jsonify({"fetched": fetched})

def scheduled_fetch():
    with app.app_context():
        syms = Symbol.query.all()
        for s in syms:
            try:
                if s.kind == "crypto":
                    price = fetch_crypto_price_coingecko(s.symbol)
                else:
                    price = fetch_stock_price_alpha_vantage(s.symbol)
                p = Price(symbol_id=s.id, price=price, fetched_at=datetime.utcnow())
                db.session.add(p)
                db.session.commit()
            except Exception as e:
                print("Error fetching", s.symbol, e)

if __name__ == '__main__':
    init_db()
    sched = BackgroundScheduler(daemon=True)
    sched.add_job(scheduled_fetch, 'interval', minutes=5)
    sched.start()
    app.run(host='0.0.0.0', port=int(os.getenv("PORT", 5000)), debug=True)

import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from src.strategy import WATCHLIST, choose_candidate

DB = Path("data/investor.db")

def connect():
    DB.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB)

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS state (
            id INTEGER PRIMARY KEY CHECK(id=1), cash_usd REAL NOT NULL DEFAULT 0,
            contributions_brl REAL NOT NULL DEFAULT 0, dividends_usd REAL NOT NULL DEFAULT 0)""")
        c.execute("INSERT OR IGNORE INTO state(id,cash_usd,contributions_brl,dividends_usd) VALUES(1,0,0,0)")
        c.execute("""CREATE TABLE IF NOT EXISTS positions (
            symbol TEXT PRIMARY KEY, qty REAL NOT NULL, avg_price REAL NOT NULL, cost REAL NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, symbol TEXT, side TEXT,
            notional REAL, price REAL, qty REAL, status TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS dividends (
            id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, symbol TEXT, amount_usd REAL, note TEXT)""")

def get_state():
    with connect() as c:
        row = c.execute("SELECT cash_usd,contributions_brl,dividends_usd FROM state WHERE id=1").fetchone()
        positions = {r[0]: {"qty": r[1], "avg_price": r[2], "cost": r[3]}
                     for r in c.execute("SELECT symbol,qty,avg_price,cost FROM positions")}
    return {"cash_usd": row[0], "contributions_brl": row[1], "dividends_usd": row[2], "positions": positions}

def add_monthly_contribution(brl, usd):
    if brl <= 0 or usd <= 0:
        raise ValueError("Aporte precisa ser maior que zero.")
    with connect() as c:
        c.execute("UPDATE state SET cash_usd=cash_usd+?, contributions_brl=contributions_brl+? WHERE id=1", (usd, brl))

def run_simulated_cycle(max_order_usd):
    state = get_state()
    choice = choose_candidate(state["cash_usd"], max_order_usd)
    if not choice:
        return None
    symbol, amount, price = choice
    # A ordem nunca excede caixa disponível nem o limite configurado.
    amount = min(amount, state["cash_usd"], max_order_usd)
    if amount < 1:
        return None
    qty = amount / price
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("UPDATE state SET cash_usd=cash_usd-? WHERE id=1", (amount,))
        old = c.execute("SELECT qty,avg_price,cost FROM positions WHERE symbol=?", (symbol,)).fetchone()
        if old:
            new_qty = old[0] + qty
            new_cost = old[2] + amount
            avg = new_cost / new_qty
            c.execute("UPDATE positions SET qty=?,avg_price=?,cost=? WHERE symbol=?", (new_qty,avg,new_cost,symbol))
        else:
            c.execute("INSERT INTO positions(symbol,qty,avg_price,cost) VALUES(?,?,?,?)", (symbol,qty,price,amount))
        c.execute("INSERT INTO orders(timestamp,symbol,side,notional,price,qty,status) VALUES(?,?,?,?,?,?,?)",
                  (now,symbol,"BUY",amount,price,qty,"SIMULATED"))
    return f"Compra simulada de US$ {amount:.2f} em {symbol} a US$ {price:.2f}."

def get_orders():
    with connect() as c:
        rows = c.execute("SELECT timestamp,symbol,side,notional,price,qty,status FROM orders ORDER BY id DESC LIMIT 30").fetchall()
    return [{"Data":r[0],"Ticker":r[1],"Lado":r[2],"Valor USD":round(r[3],2),"Preço USD":round(r[4],2),"Quantidade":round(r[5],6),"Status":r[6]} for r in rows]

def get_dividends():
    with connect() as c:
        rows = c.execute("SELECT timestamp,symbol,amount_usd,note FROM dividends ORDER BY id DESC LIMIT 30").fetchall()
    return [{"Data":r[0],"Ticker":r[1],"Valor USD":round(r[2],2),"Nota":r[3]} for r in rows]

def record_dividend(symbol, amount_usd, note="Lançamento manual"):
    if amount_usd <= 0:
        raise ValueError("Dividendo precisa ser positivo.")
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("UPDATE state SET cash_usd=cash_usd+?, dividends_usd=dividends_usd+? WHERE id=1", (amount_usd,amount_usd))
        c.execute("INSERT INTO dividends(timestamp,symbol,amount_usd,note) VALUES(?,?,?,?)", (now,symbol,amount_usd,note))

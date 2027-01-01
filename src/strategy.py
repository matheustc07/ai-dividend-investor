"""Regras transparentes de seleção. Dados demonstrativos, não cotações reais."""
WATCHLIST = {
    "SCHD": {"name": "Schwab US Dividend Equity ETF", "price": 27.00, "distribution": "quarterly", "type": "ETF"},
    "VYM":  {"name": "Vanguard High Dividend Yield ETF", "price": 125.00, "distribution": "quarterly", "type": "ETF"},
    "DGRO": {"name": "iShares Core Dividend Growth ETF", "price": 65.00, "distribution": "quarterly", "type": "ETF"},
}

def evaluate_candidates():
    rows = []
    for symbol, item in WATCHLIST.items():
        rows.append({
            "Ticker": symbol,
            "Fundo": item["name"],
            "Preço ilustrativo (USD)": item["price"],
            "Distribuição": item["distribution"],
            "Elegível para teste": "Sim",
            "Observação": "Preço fictício; confirmar cotação, taxa e composição antes de investir."
        })
    return rows

def choose_candidate(cash_usd: float, max_order_usd: float):
    """Escolhe o primeiro ETF elegível para demonstração, sem otimização por yield."""
    for symbol, item in WATCHLIST.items():
        amount = min(cash_usd, max_order_usd)
        if amount >= 1.0 and item["price"] > 0:
            return symbol, amount, item["price"]
    return None

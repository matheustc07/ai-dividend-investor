"""
Conector opcional de consulta/ordem PAPER Alpaca.
Não contém endpoint live. Não coloque chaves reais/live neste projeto.
Para a primeira fase, mantenha BROKER_MODE=local.
"""
import os

def paper_account_status():
    try:
        from alpaca.trading.client import TradingClient
    except ImportError as e:
        raise RuntimeError("Instale alpaca-py: pip install alpaca-py") from e
    key = os.getenv("ALPACA_API_KEY")
    secret = os.getenv("ALPACA_SECRET_KEY")
    if not key or not secret:
        raise RuntimeError("Configure as chaves PAPER da Alpaca no arquivo .env.")
    client = TradingClient(key, secret, paper=True)
    account = client.get_account()
    return {
        "status": str(account.status),
        "cash_usd": float(account.cash),
        "buying_power_usd": float(account.buying_power),
        "account_blocked": bool(account.trading_blocked),
    }

def submit_paper_market_order(symbol: str, notional_usd: float):
    """Submete somente uma ordem PAPER; bloqueia valores fora dos limites básicos."""
    if notional_usd < 1 or notional_usd > 10:
        raise ValueError("Limite desta versão: ordem entre US$ 1 e US$ 10.")
    if not symbol.isalpha() or len(symbol) > 6:
        raise ValueError("Ticker inválido.")
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import MarketOrderRequest
    from alpaca.trading.enums import OrderSide, TimeInForce
    key, secret = os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY")
    if not key or not secret:
        raise RuntimeError("Chaves PAPER não configuradas.")
    client = TradingClient(key, secret, paper=True)
    account = client.get_account()
    if bool(account.trading_blocked):
        raise RuntimeError("Conta bloqueada para negociação.")
    if float(account.cash) < notional_usd:
        raise RuntimeError("Caixa PAPER insuficiente.")
    order = MarketOrderRequest(symbol=symbol.upper(), notional=round(notional_usd,2),
                               side=OrderSide.BUY, time_in_force=TimeInForce.DAY)
    return client.submit_order(order_data=order)

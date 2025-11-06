from datetime import datetime, date

def money(v: float) -> str:
    try:
        return f"R$ {float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "R$ 0,00"

def today_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")

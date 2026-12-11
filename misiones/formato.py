"""Formato de cifras para el libro: coma decimal, espacio fino de millares y signo menos tipográfico."""


def es(x: float, dec: int = 2) -> str:
    """12345.678 → «12 345,68»; −0.5 → «−0,50»."""
    t = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    t = t.replace(" ", " ")
    return t.replace("-", "−")


def con(x: float, unidad: str, dec: int = 2) -> str:
    """Cifra con su unidad: con(2.0, 'kg', 1) → «2,0 kg»."""
    return f"{es(x, dec)} {unidad}"


def pc(x: float, dec: int = 1) -> str:
    """Fracción como porcentaje: pc(0.253) → «25,3 %»."""
    return es(100 * x, dec) + " %"

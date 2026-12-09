"""Number formatting in SkyBlock notation (k / M / B), always three significant digits."""

_UNITS = ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k"))


def coins(value: float) -> str:
    sign = "-" if value < 0 else ""
    v = abs(float(value))
    for limit, suffix in _UNITS:
        if v >= limit * 0.9995:  # 999_600 -> "1.00M", not "1000k"
            x = v / limit
            text = f"{x:.2f}" if x < 9.995 else f"{x:.1f}" if x < 99.95 else f"{x:.0f}"
            return f"{sign}{text}{suffix}"
    return f"{sign}{v:.0f}"


def items(n: int) -> str:
    return "1 Item" if n == 1 else f"{n} Items"

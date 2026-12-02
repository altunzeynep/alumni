from app.provider.exchange_provider import fetch_latest_rate


def get_exchange_rate(base: str = "USD", target: str = "TRY") -> dict:
    base_clean = base.upper().strip()
    target_clean = target.upper().strip()

    if base_clean == target_clean:
        return {
            "base": base_clean,
            "target": target_clean,
            "rate": 1.0,
        }

    data = fetch_latest_rate(base=base_clean, target=target_clean)
    rates = data.get("rates", {})
    if target_clean not in rates:
        raise ValueError(f"{base_clean} -> {target_clean} kuru bulunamadı.")

    return {
        "base": base_clean,
        "target": target_clean,
        "rate": rates[target_clean],
        "date": data.get("date"),
    }
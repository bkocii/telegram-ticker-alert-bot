from datetime import datetime, UTC


def is_rule_triggered(rule: dict, current_price: float, previous_price: float | None = None) -> bool:
    condition = str(rule.get("condition", "")).strip().lower()
    level = float(rule["level"])

    if condition == "above":
        return current_price > level

    if condition == "below":
        return current_price < level

    if condition == "crosses_above":
        if previous_price is None:
            return False
        return previous_price <= level < current_price

    if condition == "crosses_below":
        if previous_price is None:
            return False
        return previous_price >= level > current_price

    raise ValueError(f"Unsupported condition: {condition}")


def should_reset_rule(rule: dict, current_price: float) -> bool:
    condition = str(rule.get("condition", "")).strip().lower()
    level = float(rule["level"])

    if condition == "above":
        return current_price <= level

    if condition == "below":
        return current_price >= level

    if condition == "crosses_above":
        return current_price <= level

    if condition == "crosses_below":
        return current_price >= level

    raise ValueError(f"Unsupported condition: {condition}")


def build_alert_message(rule: dict, current_price: float) -> str:
    ticker = rule["ticker"]
    condition = str(rule["condition"]).lower()
    level = float(rule["level"])
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")

    return (
        f"Trading Alert\n"
        f"Ticker: {ticker}\n"
        f"Condition: {condition} {level}\n"
        f"Current Price: {current_price:.4f}\n"
        f"Time: {now}"
    )
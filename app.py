import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv

from logger_setup import setup_logger
from price_feed import get_price
from rules import is_rule_triggered, should_reset_rule, build_alert_message
from telegram_sender import send_telegram_message


CONFIG_PATH = "config.json"
STATE_PATH = "state.json"

load_dotenv()
logger = setup_logger()


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_state(path: str = STATE_PATH) -> dict:
    if not Path(path).exists():
        return {"triggered_rules": {}, "last_prices": {}}

    state = load_json(path)
    state.setdefault("triggered_rules", {})
    state.setdefault("last_prices", {})
    return state


def process_rules_once() -> None:
    config = load_json(CONFIG_PATH)
    state = load_state()

    rules = config.get("rules", [])

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN is missing in .env")

    if not chat_id:
        raise ValueError("TELEGRAM_CHAT_ID is missing in .env")

    triggered_rules = state.setdefault("triggered_rules", {})
    last_prices = state.setdefault("last_prices", {})

    unique_tickers = sorted({rule["ticker"] for rule in rules})
    prices = {}

    for ticker in unique_tickers:
        try:
            prices[ticker] = get_price(ticker)
            logger.info("%s: %s", ticker, prices[ticker])
        except Exception as e:
            logger.error("Failed to fetch price for %s: %s", ticker, e)

    state_changed = False

    for rule in rules:
        rule_id = rule.get("id", "unknown")
        ticker = rule["ticker"]
        current_price = prices.get(ticker)
        previous_price = last_prices.get(ticker)

        if current_price is None:
            logger.warning("Skipping rule %s, no price available for %s", rule_id, ticker)
            continue

        try:
            currently_triggered = is_rule_triggered(rule, current_price, previous_price)
            already_triggered = bool(triggered_rules.get(rule_id, False))

            if currently_triggered and not already_triggered:
                message = build_alert_message(rule, current_price)
                logger.info("TRIGGERED -> %s", message.replace("\n", " | "))

                send_telegram_message(
                    bot_token=bot_token,
                    chat_id=chat_id,
                    text=message,
                )
                logger.info("Telegram alert sent for rule %s", rule_id)

                triggered_rules[rule_id] = True
                state_changed = True

            elif currently_triggered and already_triggered:
                logger.info("Still triggered, no resend -> %s", rule_id)

            else:
                logger.info("Not triggered -> %s", rule_id)

                if already_triggered and should_reset_rule(rule, current_price):
                    logger.info("Rule reset -> %s", rule_id)
                    triggered_rules[rule_id] = False
                    state_changed = True

        except Exception as e:
            logger.error("Failed processing rule %s: %s", rule_id, e)

    for ticker, price in prices.items():
        if last_prices.get(ticker) != price:
            last_prices[ticker] = price
            state_changed = True

    if state_changed:
        save_json(STATE_PATH, state)


def main() -> None:
    config = load_json(CONFIG_PATH)
    interval = int(config.get("check_interval_seconds", 30))

    logger.info("Starting bot. Checking rules every %s seconds...", interval)

    while True:
        try:
            logger.info("--- New cycle ---")
            process_rules_once()
        except KeyboardInterrupt:
            logger.info("Bot stopped by user.")
            break
        except Exception as e:
            logger.error("Unexpected error in main loop: %s", e)

        time.sleep(interval)


if __name__ == "__main__":
    main()
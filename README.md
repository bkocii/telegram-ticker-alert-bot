# Telegram Price Alert Bot

A Python bot that monitors selected tickers and sends Telegram alerts when user-defined price conditions are met.

## Features

- Monitors ticker prices on a fixed interval
- Sends Telegram alerts for configured rules
- Supports:
  - `above`
  - `below`
  - `crosses_above`
  - `crosses_below`
- Prevents duplicate alerts while a condition remains active
- Stores last known prices and triggered state in `state.json`
- Logs activity to both console and `bot.log`

## Project Structure

```text
telegram_price_alert_bot/
│
├── app.py
├── config.json
├── state.json
├── price_feed.py
├── rules.py
├── telegram_sender.py
├── logger_setup.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── bot.log


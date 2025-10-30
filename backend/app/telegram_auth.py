# Basic validation helper for Telegram WebApp initData (see: https://core.telegram.org/bots/webapps#validating-data-received-via-the-web-app)
import hmac
import hashlib
import os

BOT_TOKEN = os.getenv('BOT_TOKEN', '')

def verify_telegram_initdata(init_data: str) -> dict:
    # init_data: key=value\nkey2=value2... (telegram passes this via WebApp)
    if not BOT_TOKEN:
        raise ValueError('BOT_TOKEN not set on server')
    data_pairs = {}
    for pair in init_data.split('\n'):
        if '=' in pair:
            k,v = pair.split('=',1)
            data_pairs[k]=v
    if 'hash' not in data_pairs:
        raise ValueError('no hash in initdata')
    received_hash = data_pairs.pop('hash')
    data_check_string = '\n'.join(f"{k}={v}" for k,v in sorted(data_pairs.items()))
    secret_key = hashlib.sha256(BOT_TOKEN.encode()).digest()
    hmac_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if hmac_hash != received_hash:
        raise ValueError('invalid init data hash')
    return data_pairs

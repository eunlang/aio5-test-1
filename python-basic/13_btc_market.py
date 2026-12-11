from decimal import Decimal

import requests

btc = requests.get("https://api.bithumb.com/public/ticker/").json()['data']

# API가 문자열로 반환한 가격을 숫자로 변환한다.
opening_price = Decimal(btc["opening_price"])
max_price = Decimal(btc["max_price"])
min_price = Decimal(btc["min_price"])

price_range = max_price - min_price

if opening_price + price_range > max_price:
    print("상승장")
else:
    print("하락장")

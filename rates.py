"""The app's own spare copy of the exchange rates (rates.json), made once a day.

The app uses it only when its other three sources fail. Rates come from fawazahmed0/exchange-api (CC0) or,
when that one is down, from Frankfurter (central banks). Exchange Rate API forbids copies, so it is never used here.
A figure is written only if the two sources agree, or if it stays close to the last copy.
"""
import datetime, json, pathlib, sys, urllib.request

CODES = '''EUR USD GBP CAD CHF SAR AED QAR ALL ARS AUD BAM BHD BRL BYN CLP CNY COP CZK DJF DKK DZD EGP GHS GNF HKD HUF IDR INR IQD
ISK JOD JPY KES KMF KRW KWD LBP LYD MDL MKD MRU MXN MYR NGN NOK NZD OMR PHP PKR PLN RON RSD RUB SDG SEK SGD SOS THB TND TRY UAH
XAF XOF YER ZAR
VND TWD BDT LKR NPR MVR MOP KZT UZS AZN GEL AMD GMD CVE CDF RWF UGX TZS ETB MUR MGA AOA MZN ZMW BWP PEN UYU PYG BOB DOP CRC GTQ JMD'''.split()
CORE = CODES[:8]  # the app refuses a file without these
FILE = pathlib.Path('rates.json')


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'MqarenRates/1.0 (mqaren.app@gmail.com)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read(2_000_000))


def exchange_api():
    for host in ('https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest', 'https://latest.currency-api.pages.dev'):
        try:
            j = get(f'{host}/v1/currencies/mad.min.json')
            return j['date'], {c: j['mad'][c.lower()] for c in CODES if c.lower() in j['mad']}
        except Exception as e:
            print('exchange-api:', host, type(e).__name__, e)


def frankfurter():
    try:
        rows = {r['quote']: r for r in get('https://api.frankfurter.dev/v2/rates?base=MAD')}
        return rows['EUR']['date'], {c: rows[c]['rate'] for c in CODES if c in rows}
    except Exception as e:
        print('frankfurter:', type(e).__name__, e)


def fresh(s):
    return s and all(s[1].get(c, 0) > 0 for c in CORE) and (datetime.date.today() - datetime.date.fromisoformat(s[0])).days <= 4


def gap(a, b):
    return max(abs(a[c] / b[c] - 1) for c in CORE)


def main():
    one, two = exchange_api(), frankfurter()
    good = [s for s in (one, two) if fresh(s)]
    print('exchange-api:', one and (one[0], len(one[1])), '· frankfurter:', two and (two[0], len(two[1])))
    if not good:
        sys.exit('no fresh source today: the last copy stays')
    last = json.loads(FILE.read_text())['mad'] if FILE.exists() else None
    if len(good) == 2:
        g = gap(good[0][1], good[1][1])
        print(f'largest gap between the two: {g:.2%}')
        ok = g < .05
    else:
        ok = last is not None and gap(good[0][1], {c: last[c.lower()] for c in CORE}) < .1
    if not ok:
        sys.exit('the figures do not agree: the last copy stays')
    date, mad = good[0]
    FILE.write_text(json.dumps({'date': date, 'mad': {c.lower(): mad[c] for c in CODES if mad.get(c, 0) > 0}}) + '\n')
    print('rates.json:', date, len(mad), 'currencies · 1 EUR =', round(1 / mad['EUR'], 4), 'MAD')


main()

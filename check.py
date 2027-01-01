"""Same limits as the app. Stops a wrong data.json before people see it."""
import datetime, json, re, sys

MAX = dict(pct=10, fixedDh=600, fixedUsd=30, overUsd=30, fixedEur=30, minDh=300, minPctDh=500, maxDh=20000,
           fix=100, min=100, cap=300, fx=10, vat=25, free=5000)
FLAGS = {'ht', 'approx', 'old', 'firstFree'}
errors = []


def check(where, fees):
    if not fees:
        errors.append(f'{where}: empty list')
    for f in fees:
        w = f"{where}/{f.get('name')}"
        if not isinstance(f.get('name'), str):
            errors.append(f'{w}: no name')
        if not re.fullmatch(r'\d{4}(-\d{2})?', f.get('asOf', '')) and not (f.get('asOf') == '' and f.get('approx')):
            errors.append(f'{w}: bad date (only an approximate figure may have none)')
        for k, v in f.items():
            if k in MAX:
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= MAX[k]:
                    errors.append(f'{w}: {k} = {v}')
            elif k in FLAGS:
                if v is not True:
                    errors.append(f'{w}: {k} must be true or absent')
            elif k not in ('name', 'asOf', 'note'):
                errors.append(f'{w}: unknown field {k}')
    if len({f['name'] for f in fees}) != len(fees):
        errors.append(f'{where}: a name appears twice')


d = json.load(open('data.json', encoding='utf-8'))
if set(d) != {'rev', 'fees', 'countries', 'sendTo'}:
    errors.append('top level fields')
if datetime.datetime.strptime(str(d['rev']), '%Y%m%d') > datetime.datetime.now() + datetime.timedelta(days=2):
    errors.append('rev is in the future: phones would refuse every file before that day')
if not re.fullmatch(r'\d{4}-\d{2}', d['fees']['updated']):
    errors.append('fees.updated')
datetime.date.fromisoformat(d['fees']['transferDate'])  # the day the transfer prices were collected
for k in ('withdraw', 'pay', 'transfer', 'receive', 'local', 'instant', 'otherAtm', 'accountFee', 'atm'):
    check(k, d['fees'][k])
for c, v in d['countries'].items():
    for k in ('withdraw', 'pay'):
        check(f'{c}/{k}', v[k])
for c, v in d['sendTo'].items():
    check(f'sendTo/{c}', v['list'])
print('\n'.join(errors) or f"data.json is fine (rev {d['rev']})")
sys.exit(bool(errors))

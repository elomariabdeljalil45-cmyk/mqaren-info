# mqaren-info

Public files of the Mqaren app (bank fee comparison).

- `data.json`: the fees the app shows. Each figure has the date of its source (`asOf`); `approx` or `old` means it is not confirmed. `transferDate` is the day the transfer prices were collected. The app reads this file a few times a day.
- `rates.json`: spare copy of the exchange rates, made twice a day by `rates.py` from [fawazahmed0/exchange-api](https://github.com/fawazahmed0/exchange-api) (or [Frankfurter](https://frankfurter.dev)). The app reads it only when its other sources fail.
- `privacy.html`: privacy policy.
- `delete-account.html`: how to delete an account.

Before changing `data.json`, raise `rev` (today's date, YYYYMMDD) and run `python3 check.py`. The app refuses a file with unknown banks or unreasonable figures.

Found a wrong figure? Write to mqaren.app@gmail.com.

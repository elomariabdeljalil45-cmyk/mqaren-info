# mqaren-info

Public files of the Mqaren app (bank fee comparison).

- `data.json`: the fees the app shows. Each figure has the date of its source (`asOf`); `approx` or `old` means it is not confirmed. The app reads this file a few times a day.
- `privacy.html`: privacy policy.
- `delete-account.html`: how to delete an account.

Before changing `data.json`, raise `rev` (today's date, YYYYMMDD) and run `python3 check.py`. The app refuses a file with unknown banks or unreasonable figures.

Found a wrong figure? Write to mqaren.app@gmail.com.

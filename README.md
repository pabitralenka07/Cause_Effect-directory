# CauseEffect — Pure Python People Directory

A pure-Python desktop **CauseEffect** master-detail application built exclusively with Python's standard library (`tkinter` + `sqlite3`), requiring zero external packages.

## Features
- **Master-detail UI**: Vertical directory on the left, profile card on the right, with distinct hover and selection states.
- **SQLite Persistence**: Automatically creates `causeeffect.db` and seeds 12 sample people on first launch.
- **Search, Sort & Pagination**: Live name search, sort order selector, and "Load more" pagination.
- **Add, Edit & Delete**: Modal form with inline validation (non-empty fields, valid phone number, non-future `YYYY-MM-DD` birthday) and delete confirmation.

## Run
```zsh
python3 app.py
```

## Run Tests
```zsh
python3 -m unittest -v test_app.py
```

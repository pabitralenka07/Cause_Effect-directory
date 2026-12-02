# 🗂️ CauseEffect — People Directory

A clean, modern **CauseEffect** master–detail desktop application built **100% in Python** using only the standard library (`tkinter` + `sqlite3`) — **zero external dependencies** required. ✨

---

## ✨ Features

- 📋 **Master–Detail Layout** — Vertical directory on the left, full profile card on the right with circular monogram avatars.
- 🎯 **Distinct Hover & Selection States** — Subtle slate hover highlight, indigo selection highlight with a left accent bar, and automatic clearing of the previous selection.
- 💾 **SQLite Persistence** — Automatically initializes `causeeffect.db` (with an index on `name`) and seeds **12 sample people** on first launch.
- 🔍 **Live Search, Sort & Pagination** — Instant name search, sorting (`Name A–Z`, `Name Z–A`, `Newest first`, `Oldest first`), and **Load more** pagination (8 items per page).
- ➕ **Add, Edit & Delete (Full CRUD)** — Modal form with inline field-level validation and a native confirmation dialog before deleting.
- 🛡️ **Input Validation** — Enforces non-empty required fields, valid telephone format (7–15 digits), and non-future birthdays (`YYYY-MM-DD`).
- 🧪 **Unit Tested** — Covered by an in-memory SQLite `unittest` suite.

---

## 🧱 Project Structure

```text
Cause_Effect-directory/
├── app.py          # 🖥️ Tkinter GUI, custom flat buttons/inputs, & master-detail controller
├── db.py           # 🗄️ SQLite repository (CRUD, search, sort, pagination, & seeding)
├── models.py       # 📦 Person & PersonInput dataclasses
├── validation.py   # ✅ Form validation with per-field error messages
├── test_app.py     # 🧪 Unit tests (in-memory SQLite + headless Tkinter)
├── .gitignore      # 🙈 Excludes __pycache__/, *.db, .venv/, etc.
└── README.md       # 📖 Project documentation
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.11+** with `tkinter` enabled (included with standard Python on macOS/Windows).

### ▶️ Run the App
```zsh
git clone https://github.com/pabitralenka07/Cause_Effect-directory.git
cd Cause_Effect-directory
python3 app.py
```

On first run, `causeeffect.db` is created automatically and populated with 12 sample profiles.

---

## 🧪 Running Tests

Run the full test suite using Python's built-in `unittest` runner:

```zsh
python3 -m unittest -v test_app.py
```

**What's tested:**
- ✅ Initial seeding (12 records) & pagination (`Load more`)
- ✅ Selecting a person & clearing the previous selection highlight
- ✅ Distinct hover vs. selection styling
- ✅ Validation errors (empty name, invalid phone, future birthday)
- ✅ Creating, editing, and deleting a person end-to-end
- ✅ Name search & reverse-alphabetical sorting

---

## 🛠️ Built With

- 🐍 **Python** (Standard Library)
- 🖼️ **Tkinter** (Desktop GUI)
- 🗄️ **SQLite3** (Embedded Database)
- 🧪 **unittest** (Test Suite)

---

## 📄 License

This project is open source and available for learning and personal use.

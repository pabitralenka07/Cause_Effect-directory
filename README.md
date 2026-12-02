<div align="center">

# 🗂️ CauseEffect — People Directory

**A sleek, zero-dependency Python master–detail desktop application powered by Tkinter & SQLite.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter-4F46E5?style=for-the-badge)](https://docs.python.org/3/library/tkinter.html)
[![Database](https://img.shields.io/badge/Database-SQLite3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-10B981?style=for-the-badge)](#)
[![Tests](https://img.shields.io/badge/Tests-6%20Passing-22C55E?style=for-the-badge)](#-testing)

</div>

---

## 📖 Overview

**CauseEffect** implements the classic **master–detail** UI pattern in pure Python. A searchable, sortable directory on the left lets you browse people and click any entry to inspect, edit, or delete their full profile on the right—backed by a local SQLite database with zero third-party packages required.

---

## 🖥️ UI Preview

```text
+-----------------------------------------------------------------------------+
|  CauseEffect   People Directory                              [+ Add person] |
+-------------------------------+---------------------------------------------+
| [ Search by name...         ] |                                             |
| [12 people]    [Name (A-Z) v] |   (AL)  Ada Lovelace          [Edit] [Del]  |
|-------------------------------|         London, United Kingdom              |
| | (AL) Ada Lovelace           | ------------------------------------------- |
| |      London, United Kingdom |                                             |
|   (AT) Alan Turing            |   📍 ADDRESS                                |
|        Wilmslow, United King..|   10 St. James's Square                     |
|   (BL) Barbara Liskov         |   London, Greater London                    |
|        Cambridge, United Sta..|   United Kingdom                            |
|   (DK) Donald Knuth           |                                             |
|        Stanford, United Stat..|   📞 TELEPHONE                              |
|                               |   +44 20 7946 0958                          |
|          [ Load more ]        |                                             |
|                               |   🎂 BIRTHDAY                               |
|                               |   December 10, 1815                         |
+-------------------------------+---------------------------------------------+
```

---

## ✨ Key Features

- 📋 **Master–Detail Split Pane** — Scrollable directory on the left and a profile detail card on the right with color-coded circular monogram avatars.
- 🎯 **Distinct Hover & Selection States** — Hovering highlights rows in soft slate; clicking applies an indigo accent bar, soft indigo background, and bold text while clearing the previous selection.
- 💾 **SQLite Persistence & Auto-Seeding** — Automatically creates `causeeffect.db` (with an index on `name`) and seeds **12 sample profiles** on first launch.
- 🔍 **Live Search, Sort & Pagination** — Debounced name search, sorting (`Name A–Z`, `Name Z–A`, `Newest first`, `Oldest first`), and **Load more** pagination (`8` items per page).
- ➕ **Full CRUD with Inline Validation** — Add or edit people in a modal dialog with per-field validation errors, plus a native confirmation prompt before deleting.
- 🪶 **Zero External Dependencies** — Built 100% with Python's standard library (`tkinter`, `sqlite3`, `dataclasses`, `datetime`, `re`, `unittest`).

---

## 🧱 Project Structure

| File | Responsibility |
|---|---|
| [`app.py`](app.py) | 🖥️ Tkinter GUI, custom flat buttons & soft-bordered inputs, modal dialog, and master–detail controller |
| [`db.py`](db.py) | 🗄️ `PersonRepository` for SQLite schema, indexing, CRUD, search, sort, pagination, and initial seeding |
| [`models.py`](models.py) | 📦 `Person` and `PersonInput` dataclasses |
| [`validation.py`](validation.py) | ✅ `validate_person_form` returning per-field validation errors |
| [`test_app.py`](test_app.py) | 🧪 `unittest` suite using an in-memory SQLite database |
| [`.gitignore`](.gitignore) | 🙈 Ignores `__pycache__/`, `*.db`, `.venv/`, and cache files |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+** with `tkinter` enabled (included in standard macOS/Windows Python installers).

### Clone & Run
```zsh
git clone https://github.com/pabitralenka07/Cause_Effect-directory.git
cd Cause_Effect-directory
python3 app.py
```

> 💡 On first launch, `causeeffect.db` is created automatically and seeded with 12 sample people.

---

## 🛡️ Validation Rules & Shortcuts

| Field | Validation Rule |
|---|---|
| **Full name, Street, City, State, Country** | Required, non-empty after trimming whitespace |
| **Telephone** | Valid phone format containing **7–15 digits** (e.g., `+1 (555) 123-4567`) |
| **Birthday** | Valid `YYYY-MM-DD` date, **not in the future** |

- Press **`Esc`** inside the Add/Edit modal to close it without saving.

---

## 🧪 Testing

Run the full test suite with Python's built-in `unittest` runner:

```zsh
python3 -m unittest -v test_app.py
```

**Test Coverage (`6` tests):**
- ✅ Initial seeding (`12` records) & pagination (`8` per page + `Load more`)
- ✅ Selecting a person & clearing the previous selection highlight
- ✅ Distinct hover vs. selection styling
- ✅ Form validation errors (empty name, invalid phone, future birthday)
- ✅ End-to-end create, edit, and delete flows
- ✅ Case-insensitive name search & reverse-alphabetical sorting

---

## 📄 License

Open source and available for learning and personal use.

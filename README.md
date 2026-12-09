# 💰 Expense Tracker — Excel as a Database

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![OpenPyXL](https://img.shields.io/badge/OpenPyXL-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Excel as DB](https://img.shields.io/badge/Database-Excel_File-217346?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-30_passing-0A9EDC?style=for-the-badge)
![Layered](https://img.shields.io/badge/Architecture-Layered-8B5CF6?style=for-the-badge)
![Learning](https://img.shields.io/badge/Purpose-Case_Study-FFB454?style=for-the-badge)

**A beginner-to-intermediate case study — a full app whose database is a single Excel file.**

*CRUD · Validation · Business rules · Reporting — all in one file you can open in Excel*

[✨ Features](#-features) • [🚀 Installation](#-installation) • [🗄️ Excel as a Database](#-how-excel-is-used-as-a-database) • [🧪 Tests](#-tests) • [⚠️ Limitations](#-limitations-why-this-is-not-production-architecture)

</div>

---

## 📖 Overview

**Expense Tracker** is a **beginner-to-intermediate case study**: a small Streamlit app whose **database is a single Excel file** *(`data/expenses.xlsx`)*.

### Core Idea

> **The database is a file you already know how to open.**
>
> **Demonstrates CRUD, validation, business rules, and reporting** — **all on top of an Excel workbook.**

### The Layered Flow

```mermaid
flowchart LR
    UI["🖥️ UI<br/>Streamlit pages"] --> Services["⚙️ Services<br/>CRUD + business rules"]
    Services --> ExcelDB["🗄️ excel_db.py<br/><em>only module that touches the file</em>"]
    ExcelDB --> File[("📊 expenses.xlsx<br/>Expenses · Categories")]

    style UI fill:#FF4B4B,color:#fff
    style Services fill:#8B5CF6,color:#fff
    style ExcelDB fill:#22C55E,color:#fff
    style File fill:#217346,color:#fff
```

---

## ✨ Features

<div align="center">

| 📊 Dashboard | 📋 Expenses (Read) |
|:---:|:---:|
| **Total records · total spent · this-month spend · average** · **budget alerts** · **category bar chart · monthly line chart · latest expenses** | **Table with text search, category and date filters** · **"Record details" view** |
| **➕ Add Expense (Create)** | **✏️ Edit Expense (Update)** |
| **Validated form** · **blocks duplicates** · **second tab adds categories** | **Pick a record, edit it, save back to Excel** |
| **🗑️ Delete Expense** | **📈 Reports** |
| **Pick a record, tick a confirmation box, then delete** | **Filter by date and category** · **summaries by category / month / payment method** · **download as Excel** |

</div>

---

## 🛠️ Stack

<div align="center">

| Library | Role |
|:-------:|------|
| **Python 3.9+** | Language |
| **Streamlit** | UI |
| **Pandas** | DataFrame operations |
| **OpenPyXL** | Excel read/write |

</div>

---

## 🚀 Installation

```bash
cd expense_tracker
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m src.seed                # optional: (re)create the sample data
streamlit run app.py              # opens http://localhost:8501
```

> 💡 **If `data/expenses.xlsx` is deleted, the app recreates an empty one** *(with default categories)* **on startup.**

---

## 🏗️ Project Structure

```
expense_tracker/
├── app.py                 Streamlit entry point + sidebar navigation
├── requirements.txt
├── README.md
│
├── data/
│   └── expenses.xlsx      the "database" (auto-created if missing)
│
├── src/
│   ├── config.py          file path · sheet names · columns · constants
│   ├── excel_db.py        ONLY module that touches the file
│   │                      (data-access layer)
│   ├── validators.py      input validation (pure functions)
│   ├── services.py        CRUD + business rules
│   │                      (duplicates, category-in-use)
│   ├── reports.py         summaries · budget status
│   │                      · Excel export
│   ├── seed.py            creates the sample data
│   └── ui/                one module per page
│                          + shared helpers (common.py)
│
└── tests/
    └── test_crud.py       30 unit tests (unittest)
```

### 🎯 Layering Principle

> **`UI → services → excel_db → .xlsx`**
>
> **Each layer only talks to the one below it.**

### System Overview

```mermaid
flowchart TB
    subgraph UI["🖥️ UI Layer (Streamlit)"]
        Dashboard["Dashboard"]
        Expenses["Expenses"]
        Add["Add Expense"]
        Edit["Edit Expense"]
        Delete["Delete Expense"]
        Reports["Reports"]
    end

    subgraph SERVICES["⚙️ Services Layer"]
        CRUD["CRUD operations"]
        Rules["Business rules<br/>duplicates · category-in-use<br/>budget thresholds"]
    end

    subgraph VALIDATORS["✅ Validators (Pure)"]
        Validate["Amount · date · category<br/>required fields"]
    end

    subgraph EXCELDB["🗄️ Data Access"]
        DB["excel_db.py<br/><em>the only module that touches the file</em>"]
    end

    subgraph STORAGE["📊 Storage"]
        File[("expenses.xlsx<br/>Expenses · Categories")]
    end

    UI --> SERVICES
    SERVICES --> VALIDATORS
    SERVICES --> EXCELDB
    EXCELDB --> STORAGE

    style UI fill:#FF4B4B,color:#fff
    style SERVICES fill:#8B5CF6,color:#fff
    style VALIDATORS fill:#FFB454,color:#000
    style EXCELDB fill:#22C55E,color:#fff
    style STORAGE fill:#217346,color:#fff
```

### Design Principles

<div align="center">

| Principle | Implementation |
|:---------:|---------------|
| **🧱 Layers talk only downward** | **`UI → services → excel_db → .xlsx`** — **each layer only talks to the one below it** |
| **🔒 One module touches the file** | **`excel_db.py` is the ONLY module that reads or writes `expenses.xlsx`** |
| **🧪 Pure validators** | **`validators.py` contains pure functions** — **testable without touching files** |
| **🛡️ Atomic writes** | **Every save writes to a temp file, then swaps it over the real file** *(`os.replace`)* — **a crash mid-save cannot corrupt the database** |
| **🤝 Friendly errors** | **Open/locked files and corrupt files raise a friendly `DatabaseError`** |
| **🩹 Resilient to hand-edits** | **Unreadable dates become empty · non-numeric amounts become 0 · rows without an ID are ignored · deleted sheets/columns are recreated** |
| **📏 Real business rules** | **Amount > 0 · no future dates · category must exist · no duplicates · category-in-use cannot be deleted · 80% / 100% budget alerts** |
| **🔌 Swappable backend** | **Replace `excel_db.py` with a SQLite version** — **the rest of the code would not change** — **that is the point of the layered design** |

</div>

---

## 🗄️ How Excel Is Used as a Database

<div align="center">

| Database Concept | Excel Equivalent Here |
|:----------------:|----------------------|
| **Database** | **`data/expenses.xlsx`** |
| **Table** | **A worksheet** *(`Expenses`, `Categories`)* |
| **Column** | **Header cell in row 1** |
| **Row / record** | **One row** |
| **Primary key** | **`expense_id`** *(`EXP-0001`)* **/ `category_id`** *(`CAT-0001`)* — **highest number + 1** |
| **Foreign key** | **`Expenses.category` holds a `Categories.name`** *(checked in code)* |
| **Query (WHERE)** | **Pandas filtering on a DataFrame** |
| **INSERT / UPDATE / DELETE** | **Change the DataFrame, then save** |

</div>

### 🔄 Load-Modify-Save

> **Each operation reads all sheets into DataFrames, changes them in memory, writes every sheet to a temporary file, then swaps it over the real file** *(`os.replace`)*.
>
> **A crash mid-save cannot corrupt the database.**

### 🩹 Handling Missing or Invalid Data

<div align="center">

| Problem | Behavior |
|:-------:|----------|
| **Unreadable dates** | **Become empty** |
| **Non-numeric amounts** | **Become 0** |
| **Rows without an ID** | **Ignored** |
| **Deleted sheets or columns** | **Recreated** |

</div>

> ✅ **A hand-edited file will NOT crash the app.**

### 📏 Business Rules

<div align="center">

| Rule | Enforcement |
|:----:|-------------|
| **Amount > 0** | **Validated before saving** |
| **No future dates** | **Validated before saving** |
| **Category must exist** | **Checked against the Categories sheet** |
| **No duplicate expense** | **Same date + category + description + amount is rejected** |
| **Category with expenses cannot be deleted** | **Checked in `services.py`** |
| **Budget alert** | **At 80% and over 100%** |

</div>

---

## ⚠️ Limitations *(Why This Is Not Production Architecture)*

> **Honest about what an Excel-as-a-database approach cannot do.**

<div align="center">

| Limitation | Details |
|:----------:|---------|
| **📝 Whole file rewritten on every change** | **Fine for thousands of rows** — **slow for millions** |
| **👥 No concurrent users** | **Two people saving at once can overwrite each other** *(last write wins)* |
| **🚫 No transactions, indexes, or enforced foreign keys** | — |
| **🔒 Excel must be closed on Windows** while the app saves | — |

</div>

> 💡 **Great for learning, prototypes, and single-user tools** — **use SQLite or PostgreSQL when you outgrow it.**

---

## 🧪 Tests

```bash
python -m unittest -v        # or: pytest
```

> ✅ **Tests use a temporary Excel file** — **never your real data.**

### What's Covered — 30 Unit Tests

<div align="center">

| Area | Coverage |
|:----:|:--------:|
| **File creation and corrupt-file handling** | ✅ |
| **Create** — ID generation · required fields · invalid amounts · future date · unknown category · duplicates | ✅ |
| **Read** — get one · missing ID · search · category/date filters | ✅ |
| **Update** — saves · other rows untouched · no self-duplicate · validation | ✅ |
| **Delete** — removes row · missing ID · IDs not reused · category-in-use rule | ✅ |
| **Reports** — summary · over-budget status · Excel export | ✅ |

</div>

---

## 🖥️ Application Screens

<div align="center">

| # | Page | Description |
|:-:|:----:|-------------|
| **1** | **Dashboard** | **Four metric cards · red/yellow budget banners · two charts side by side · budget table** |
| **2** | **Expenses** | **Three filter inputs above a sortable table · caption shows "N of M records — total $X"** |
| **3** | **Add Expense** | **Two-column form · every validation message is shown at once** |
| **4** | **Edit / Delete** | **Dropdown of records** *("EXP-0007 \| 2026-11-03 \| Coffee \| $2.50")* · **delete button stays disabled until confirmed** |
| **5** | **Reports** | **Filters · summary tables · charts · "Download report as Excel" button** |

</div>

---

## 🗺️ Roadmap

### ✅ Current

- [x] Python 3.9+ with Streamlit, Pandas, and OpenPyXL
- [x] Excel file as the database — `data/expenses.xlsx`
- [x] Auto-created on first run if missing
- [x] **Dashboard** — total records, total spent, this-month spend, average, budget alerts, category bar chart, monthly line chart, latest expenses
- [x] **Expenses (Read)** — table with text search, category and date filters, record details view
- [x] **Add Expense (Create)** — validated form, blocks duplicates, second tab adds categories
- [x] **Edit Expense (Update)** — pick a record, edit it, save back to Excel
- [x] **Delete Expense** — pick a record, tick a confirmation box, then delete
- [x] **Reports** — filter by date and category, summaries by category/month/payment method, download as Excel
- [x] **Layered architecture** — `UI → services → excel_db → .xlsx`
- [x] **`excel_db.py` is the ONLY module that touches the file**
- [x] **Atomic writes** via `os.replace`
- [x] **Friendly `DatabaseError`** for open/locked or corrupt files
- [x] **Resilient to hand-edits** — unreadable dates, non-numeric amounts, missing IDs, deleted sheets/columns
- [x] **Business rules** — amount > 0, no future dates, category must exist, no duplicates, category-in-use cannot be deleted, 80% / 100% budget alerts
- [x] **Pure validators** in `validators.py`
- [x] **30 unit tests** with a temporary Excel file
- [x] **Sample data seeder** via `python -m src.seed`
- [x] **Honest limitations section** — why Excel is not production architecture

### 🔜 Ideas to Extend

- [ ] **Edit categories** — beyond just adding
- [ ] **Recurring expenses** — monthly, weekly
- [ ] **CSV import** — for bulk entry
- [ ] **User login** — for multi-user deployments
- [ ] **SQLite replacement** — swap `excel_db.py` for a SQLite version *(the rest of the code would not change — that is the point of the layered design)*
- [ ] **PostgreSQL replacement** — for production-scale deployments
- [ ] **Additional reports** — by payment method, by tag
- [ ] **Budget editing UI** — currently set in config
- [ ] **Multi-currency support**
- [ ] **Localization** — bilingual UI

---

## 🤝 Contributing

Contributions are welcome. Please:

1. Fork the repository
2. **Keep the layering strict** — `UI → services → excel_db → .xlsx` — **never skip a layer**
3. **Keep `excel_db.py` the ONLY module that touches the file**
4. **Keep validators pure** — no file access in `validators.py`
5. **Preserve atomic writes** — never write directly to the real file
6. **Preserve the friendly `DatabaseError`** — never let a stack trace reach the UI
7. **Add tests for any new rule or CRUD operation**
8. **Update the Limitations section** when changing a limitation
9. **Never claim Excel is production-grade** — the **Limitations** section is the honest framing
10. Submit a Pull Request

### Guidelines

- **Never access the Excel file outside `excel_db.py`**
- **Never write to the real file without `os.replace`**
- **Never bypass a business rule** for convenience
- **Never break the tests** — they run against a temporary file
- **Never present a stub as a feature**

---

## 📜 License

MIT — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **Streamlit** — for making data apps approachable
- **Pandas and OpenPyXL** — for making Excel a workable "database"
- **Every developer who's ever wanted a database without a database** — this one's for you

---

<div align="center">

### 💰 TRACK. VALIDATE. REPORT. EXPORT.

**A beginner-to-intermediate case study — a full app whose database is a single Excel file.**

**CRUD · Validation · Business rules · Reporting — layered, tested, and honest about its limits.**

<br>

> 📊 **Open `data/expenses.xlsx` in Excel** — **that is the database.**

<br>

⭐ If Expense Tracker helped you learn layered design, consider giving it a star.

<br>

[⬆ Back to Top](#-expense-tracker--excel-as-a-database)

</div>

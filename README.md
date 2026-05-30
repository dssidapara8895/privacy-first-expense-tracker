# Privacy-First Expense Tracker

A privacy-first expense tracking and analytics application built with Python and Streamlit. This project helps users upload transaction files, extract and clean spending data, categorize expenses, review transactions, store results locally, and analyze personal spending patterns without connecting directly to a bank account.

## Project Purpose

Most budgeting and finance apps ask users to connect their bank accounts or share sensitive financial access. This project takes a safer and more transparent approach. Instead of connecting to a bank, users can manually upload a CSV file or credit card statement PDF. The app then processes the file locally, extracts transactions, standardizes merchant names, assigns spending categories, saves the cleaned data in SQLite, and displays financial insights through an interactive dashboard.

The goal of this project is to demonstrate a complete data workflow:

* Data ingestion from CSV and PDF files
* OCR-based extraction for scanned statements
* Data cleaning and normalization
* Rule-based categorization
* Local database storage
* Interactive financial analytics
* Manual review and correction
* Export of cleaned data

This is designed as a portfolio project for data analytics, finance analytics, business analytics, and banking-related co-op roles.

## Key Features

### File Upload

The app supports multiple input types:

* CSV transaction files
* Text-based PDF credit card statements
* Image/scanned PDF statements using OCR fallback

If no file is uploaded, the app uses sample transaction data so the dashboard can still be tested.

### PDF and OCR Parsing

The app first tries to extract text from a PDF using `pdfplumber`. If no usable transaction data is found, it falls back to OCR using `pytesseract` and `PyMuPDF`.

This allows the project to support both:

* normal text-based statements
* scanned or image-based statements

Because credit card statements vary by bank and format, the app also includes manual review/editing so users can correct extracted transactions.

### Merchant Normalization

Merchant names can appear in different formats on statements. The app standardizes common merchant names so analytics are cleaner.

Example:

```text
TMHRTNS → Tim Hortons
WAL-MART → Walmart
TTC PRESTO → TTC Presto
```

This improves dashboard accuracy by grouping similar merchants together.

### Expense Categorization

The app uses rule-based categorization to assign transactions into categories such as:

* Groceries
* Dining
* Transportation
* Subscriptions
* Other

The categorization logic is stored in a separate module, making it easy to expand later.

### Needs vs Wants Classification

Each transaction is also classified as either:

* Need
* Want

This helps users understand how much of their spending is essential versus optional.

Example:

```text
Groceries → Need
Transportation → Need
Dining → Want
Subscriptions → Want
```

Users can manually edit these labels if needed.

### Manual Transaction Review

The dashboard includes an editable transaction table. Users can review parsed transactions and manually correct:

* category
* expense type
* merchant information
* amounts if needed

This is important because OCR and PDF parsing are not always perfect.

### Local SQLite Storage

Cleaned and reviewed transactions are saved into a local SQLite database.

This supports the privacy-first design because data stays local and does not require cloud storage or external financial account access.

### Interactive Dashboard

The Streamlit dashboard includes:

* transaction table
* total spending KPI
* estimated next-month spending KPI
* transaction count KPI
* spending by category chart
* category summary table
* Needs vs Wants pie chart
* monthly spending trend chart
* top merchants chart
* merchant summary table
* sidebar filters
* reset filters button
* cleaned CSV download

### Forecasting

The app estimates next-month spending based on average monthly spending from the available transaction data.

For example, if the dataset contains March, April, and May spending, the app calculates the average monthly spending and uses that as the next-month estimate.

### Export Cleaned Data

After processing and reviewing transactions, users can download the cleaned dataset as a CSV file.

This allows the cleaned data to be reused in Excel, Power BI, Tableau, or other analytics tools.

## Tech Stack

| Area                 | Tools                        |
| -------------------- | ---------------------------- |
| Programming Language | Python                       |
| Web App Framework    | Streamlit                    |
| Data Processing      | Pandas, NumPy                |
| PDF Parsing          | pdfplumber                   |
| OCR Support          | pytesseract, PyMuPDF, Pillow |
| Database             | SQLite                       |
| Visualization        | Plotly                       |
| Testing              | pytest                       |
| Code Quality         | Ruff                         |
| Version Control      | Git, GitHub                  |

## Project Architecture

```text
User Uploads CSV/PDF
        |
        v
File Parser
        |
        |-- CSV Reader
        |-- Text-based PDF Parser
        |-- OCR Fallback Parser
        |
        v
Raw Transactions
        |
        v
Merchant Normalization
        |
        v
Expense Categorization
        |
        v
Needs vs Wants Classification
        |
        v
Manual Review/Edit
        |
        v
SQLite Database
        |
        v
Interactive Dashboard + CSV Export
```

## Folder Structure

```text
privacy-first-expense-tracker/
│
├── app.py
├── requirements.txt
├── pytest.ini
├── README.md
├── .gitignore
│
├── config/
│   ├── category_rules.yaml
│   └── merchant_aliases.yaml
│
├── data/
│   └── sample/
│       └── sample_transactions.csv
│
├── pages/
│
├── src/
│   ├── __init__.py
│   │
│   ├── analytics/
│   │   ├── __init__.py
│   │   └── metrics.py
│   │
│   ├── categorize/
│   │   ├── __init__.py
│   │   └── rules.py
│   │
│   ├── forecasts/
│   │   ├── __init__.py
│   │   └── predictor.py
│   │
│   ├── merchants/
│   │   ├── __init__.py
│   │   └── resolver.py
│   │
│   ├── parsing/
│   │   ├── __init__.py
│   │   └── pdf_parser.py
│   │
│   └── storage/
│       ├── __init__.py
│       └── database.py
│
└── tests/
    └── test_categorizer.py
```

## Module Breakdown

### `app.py`

Main Streamlit application. Handles file upload, dashboard layout, filters, charts, editable transaction table, database save, and CSV export.

### `src/parsing/pdf_parser.py`

Handles CSV loading, PDF text extraction, OCR fallback, transaction parsing, and debug text extraction.

### `src/merchants/resolver.py`

Normalizes merchant names so similar names are grouped together.

### `src/categorize/rules.py`

Applies rule-based expense categorization.

### `src/analytics/metrics.py`

Calculates total spending, spending by category, and top merchants.

### `src/forecasts/predictor.py`

Estimates next-month spending using average monthly spending.

### `src/storage/database.py`

Creates and writes to the local SQLite database.

### `tests/test_categorizer.py`

Contains unit tests for the categorization logic.

## How to Run Locally

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd privacy-first-expense-tracker
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Streamlit app

```bash
streamlit run app.py
```

The app will open in the browser at:

```text
http://localhost:8501
```

## OCR Setup Note

This project uses `pytesseract` for OCR. The Python package is included in `requirements.txt`, but Tesseract OCR software must also be installed on the system.

For Windows, install Tesseract OCR separately. One option is:

```bash
winget install UB-Mannheim.TesseractOCR
```

The app is configured to use the common Windows installation path:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If Tesseract is installed in a different location, update the path in:

```text
src/parsing/pdf_parser.py
```

## Testing

Run unit tests:

```bash
pytest
```

Expected result:

```text
5 passed
```

## Code Quality

Run Ruff check:

```bash
ruff check .
```

Format the code:

```bash
ruff format .
```

## Privacy and Security

This project is designed to avoid direct bank account connections. Uploaded files are processed locally and cleaned transaction data is saved only in a local SQLite database.

The following folders are intentionally ignored by Git:

```text
data/raw/
data/processed/
```

This prevents real statements, uploaded files, and local databases from being pushed to GitHub.

Important:

* Do not upload real bank or credit card statements to GitHub.
* Do not use real financial data in public demos.
* Use only fake or anonymized sample data for LinkedIn, GitHub, or Streamlit Cloud deployment.

## Current Limitations

PDF and OCR parsing are difficult because every bank formats statements differently. The current version supports CSV files, text-based PDFs, OCR-based PDFs, and tested statement formats, but some complex statements may still require parser adjustments.

Known limitations:

* Password-protected PDFs are not supported.
* Very blurry scanned PDFs may not parse accurately.
* Some bank-specific layouts may need custom parsing rules.
* OCR output may require manual review.
* Public deployment should use only sample data.

## Future Improvements

Planned improvements include:

* Add more bank-specific parsers
* Add statement summary extraction
* Add recurring transaction detection
* Add budget targets and alerts
* Add editable category rules in the UI
* Add transaction search
* Add monthly comparison insights
* Add anomaly detection for unusual spending
* Improve OCR accuracy for complex layouts
* Add hosted demo using fake sample data
* Add authentication for private deployments

## Portfolio Value

This project demonstrates practical data and finance technology skills, including:

* data extraction from CSV and PDF files
* OCR processing for scanned documents
* data cleaning and transformation
* merchant name normalization
* rule-based classification
* SQLite database storage
* interactive dashboard development
* financial KPI calculation
* testing and code quality checks
* privacy-first application design

It is especially relevant for roles such as:

* Data Analyst Co-op
* Business Analyst Co-op
* Financial Analyst Co-op
* Risk Analyst Co-op
* Banking Technology Co-op
* Business Intelligence Co-op
* Data Engineering Intern

## Interview Explanation

A clear way to explain this project:

```text
I built a privacy-first expense tracking app using Python and Streamlit. Instead of connecting directly to bank accounts, the app lets users upload CSV or PDF statements. It extracts transactions, uses OCR when needed, normalizes merchant names, categorizes expenses, allows manual review, stores the cleaned data locally in SQLite, and shows spending insights through charts and KPIs. The project demonstrates data cleaning, document parsing, local storage, dashboarding, and privacy-focused design.
```

## Status

Current version: Working MVP completed

Completed features:

* CSV upload
* PDF upload
* OCR fallback
* Merchant normalization
* Expense categorization
* Needs vs Wants classification
* Manual transaction review
* SQLite saving
* Filters
* Charts
* Forecasting
* Cleaned CSV export
* Unit tests
* Code quality checks

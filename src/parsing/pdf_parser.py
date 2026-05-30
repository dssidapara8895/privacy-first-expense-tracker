import re
from datetime import datetime, timedelta
from pathlib import Path

import fitz
import pandas as pd
import pdfplumber
import pytesseract
from PIL import Image

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if Path(TESSERACT_PATH).exists():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def load_sample_transactions(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)

    df["date"] = pd.to_datetime(df["date"])
    df["amount"] = df["amount"].astype(float)

    return df


def extract_statement_start_date(text: str) -> datetime:
    match = re.search(
        r"Statement Period\s+(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})",
        text,
        re.IGNORECASE,
    )

    if match:
        day = int(match.group(1))
        month_name = match.group(2)
        year = int(match.group(3))

        try:
            month = datetime.strptime(month_name, "%b").month
            return datetime(year, month, day)
        except ValueError:
            pass

    return datetime(2026, 1, 1)


def clean_merchant_text(raw_merchant: str) -> str:
    merchant = raw_merchant.strip()

    merchant = re.sub(r"\s+", " ", merchant)
    merchant = re.sub(
        r"\b(ANYTOWN|BIG CITY|TINYVILLE|GLENDALE|PEORIA|NEW YORK)\b",
        "",
        merchant,
        flags=re.IGNORECASE,
    )
    merchant = re.sub(r"\b(USA|AZ|NY|NSW)\b", "", merchant, flags=re.IGNORECASE)
    merchant = re.sub(r"\s+", " ", merchant)

    return merchant.strip().title()


def extract_transactions_from_text(text: str) -> list[dict]:
    transactions = []
    fallback_date = extract_statement_start_date(text)
    fallback_counter = 0

    lines = text.split("\n")

    ignore_keywords = [
        "statement",
        "account number",
        "credit line",
        "payment due",
        "previous balance",
        "new balance",
        "finance charge",
        "annual percentage",
        "customer service",
        "payment coupon",
        "opening balance",
        "closing balance",
        "credit limit",
        "available credit",
        "total amount owing",
    ]

    for line in lines:
        line = line.strip()

        if not line:
            continue

        line_lower = line.lower()

        if any(keyword in line_lower for keyword in ignore_keywords):
            continue

        # Format 1:
        # 2026-03-01 Tim Hortons 5.75
        match_standard = re.match(
            r"(\d{4}-\d{2}-\d{2})\s+(.+?)\s+\$?(-?\d+\.\d{2})$",
            line,
        )

        if match_standard:
            transactions.append(
                {
                    "date": match_standard.group(1),
                    "merchant": clean_merchant_text(match_standard.group(2)),
                    "amount": float(match_standard.group(3)),
                }
            )
            continue

        # Format 2:
        # 03/01/2026 Tim Hortons 5.75
        match_slash_date = re.match(
            r"(\d{1,2}/\d{1,2}/\d{2,4})\s+(.+?)\s+\$?(-?\d+\.\d{2})$",
            line,
        )

        if match_slash_date:
            date_value = pd.to_datetime(match_slash_date.group(1))
            transactions.append(
                {
                    "date": date_value.strftime("%Y-%m-%d"),
                    "merchant": clean_merchant_text(match_slash_date.group(2)),
                    "amount": float(match_slash_date.group(3)),
                }
            )
            continue

        # Format 3:
        # OVT606 THEHOME STORE GLENDALE AZ 67.82
        # OV2706 THEHOMESTORE PEORIA AZ 12.00
        # O26 ABC COMPANY INC NEW YORK NY 10.00
        match_statement_line = re.match(
            r"^[A-Z0-9]{2,10}\s+(.+?)\s+\$?(\d+\.\d{2})$",
            line,
            re.IGNORECASE,
        )

        if match_statement_line:
            merchant = clean_merchant_text(match_statement_line.group(1))
            amount = float(match_statement_line.group(2))

            # Skip payment/refund lines for expense tracking
            if "payment" in merchant.lower() or "thank you" in merchant.lower():
                continue

            transaction_date = fallback_date + timedelta(days=fallback_counter)
            fallback_counter += 1

            transactions.append(
                {
                    "date": transaction_date.strftime("%Y-%m-%d"),
                    "merchant": merchant,
                    "amount": amount,
                }
            )

    return transactions


def parse_pdf_with_text(file_path: str) -> list[dict]:
    transactions = []

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()

            if not text:
                continue

            transactions.extend(extract_transactions_from_text(text))

    return transactions


def parse_pdf_with_ocr(file_path: str) -> list[dict]:
    transactions = []

    pdf_document = fitz.open(file_path)

    for page in pdf_document:
        pix = page.get_pixmap(dpi=200)

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples,
        )

        text = pytesseract.image_to_string(image)
        transactions.extend(extract_transactions_from_text(text))

    pdf_document.close()

    return transactions


def parse_pdf_statement(file_path: str) -> pd.DataFrame:
    transactions = parse_pdf_with_text(file_path)

    if not transactions:
        transactions = parse_pdf_with_ocr(file_path)

    df = pd.DataFrame(transactions)

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["amount"] = df["amount"].astype(float)

    return df


def extract_pdf_text_for_debug(file_path: str) -> str:
    all_text = ""

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                all_text += text + "\n"

    if all_text.strip():
        return all_text

    pdf_document = fitz.open(file_path)

    for page in pdf_document:
        pix = page.get_pixmap(dpi=200)

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples,
        )

        text = pytesseract.image_to_string(image)
        all_text += text + "\n"

    pdf_document.close()

    return all_text

def normalize_merchant_name(merchant: str) -> str:
    merchant_lower = merchant.lower().strip()

    merchant_aliases = {
        "tim hortons": ["tim hortons", "tmhrtns", "tims"],
        "walmart": ["walmart", "wal-mart"],
        "netflix": ["netflix"],
        "ttc presto": ["ttc", "presto", "ttc presto"],
        "starbucks": ["starbucks", "sbux"],
        "no frills": ["no frills", "nofrills"],
        "uber": ["uber", "uber trip"],
        "spotify": ["spotify"],
    }

    for clean_name, aliases in merchant_aliases.items():
        for alias in aliases:
            if alias in merchant_lower:
                return clean_name.title()

    return merchant.strip().title()

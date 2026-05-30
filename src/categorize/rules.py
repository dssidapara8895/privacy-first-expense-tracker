def categorize_transaction(merchant: str) -> str:
    merchant_lower = merchant.lower()

    if any(
        word in merchant_lower
        for word in ["tim hortons", "starbucks", "mcdonald", "restaurant", "coffee"]
    ):
        return "Dining"

    if any(
        word in merchant_lower
        for word in ["walmart", "no frills", "freshco", "grocery"]
    ):
        return "Groceries"

    if any(word in merchant_lower for word in ["ttc", "presto", "uber", "lyft"]):
        return "Transportation"

    if any(word in merchant_lower for word in ["netflix", "spotify", "amazon prime"]):
        return "Subscriptions"

    return "Other"

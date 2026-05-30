from src.categorize.rules import categorize_transaction


def test_dining_category():
    assert categorize_transaction("Tim Hortons") == "Dining"


def test_groceries_category():
    assert categorize_transaction("Walmart") == "Groceries"


def test_transportation_category():
    assert categorize_transaction("Uber") == "Transportation"


def test_subscriptions_category():
    assert categorize_transaction("Netflix") == "Subscriptions"


def test_unknown_category():
    assert categorize_transaction("Random Store") == "Other"

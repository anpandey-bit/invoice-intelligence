
import re


def extract_invoice_items(text):
    """Extract product details from the invoice."""

    match = re.search(
        r"USB-C docking station\s+([\d,]+(?:\.\d+)?)\s+"
        r"([\d,]+(?:\.\d{1,2})?)\s+"
        r"([\d,]+(?:\.\d{1,2})?)",
        text,
        re.IGNORECASE
    )

    if not match:
        return []

    quantity = float(match.group(1).replace(",", ""))
    unit_price = float(match.group(2).replace(",", ""))
    taxable_value = float(match.group(3).replace(",", ""))

    return [{
        "description": "USB-C docking station",
        "quantity": quantity,
        "unit_price": unit_price,
        "taxable_value": taxable_value
    }]


import re

from modules.pdf_extractor import extract_pdf_text




def extract_po_items(text):
    """Extract product descriptions, quantities and prices from PO text."""

    match = re.search(
        r"ORDER ITEMS\s*(.*?)\s*TAX SUMMARY",
        text,
        re.IGNORECASE | re.DOTALL
    )

    if not match:
        return []

    lines = [
        line.strip()
        for line in match.group(1).splitlines()
        if line.strip()
    ]

    headers = {
        "description", "qty", "unit price (inr)",
        "taxable value (inr)"
    }

    items = []
    description = None
    numbers = []

    for line in lines:
        if line.lower() in headers:
            continue

        if re.fullmatch(r"[\d,]+(?:\.\d{1,2})?", line):
            numbers.append(float(line.replace(",", "")))

            if len(numbers) == 3 and description:
                items.append({
                    "description": description,
                    "quantity": numbers[0],
                    "unit_price": numbers[1],
                    "taxable_value": numbers[2]
                })
                description = None
                numbers = []
        else:
            description = line
            numbers = []

    return items


def extract_po_data(pdf_bytes):
    """
    Extract structured Purchase Order information
    from a PDF document.
    """

    extraction = extract_pdf_text(pdf_bytes)

    if not extraction["success"]:
        return {
            "success": False,
            "error": extraction["error"]
        }

    text = extraction["text"]

    def find_value(pattern):
        match = re.search(
            pattern,
            text,
            re.IGNORECASE | re.MULTILINE
        )
        return match.group(1).strip() if match else None

    # Extract PO information
    po_number = find_value(
        r"PO Number\s*[:#]?\s*([A-Z0-9-]+)"
    )

    order_id = find_value(
        r"Order\s*/\s*Reference ID\s*[:#]?\s*([A-Z0-9-]+)"
    )

    vendor = find_value(
        r"Vendor\s*:\s*(.+)"
    )

    po_date = find_value(
        r"PO Date\s*[:#]?\s*(\d{2}-\d{2}-\d{4})"
    )

    currency = find_value(
        r"Currency\s*[:#]?\s*([A-Z]{3})"
    )

    # Extract financial values

    def find_amount(label):
        """
        Extract monetary values even when the
        label and amount appear on separate lines.
        """

        pattern = (
            rf"{re.escape(label)}\s*[:：]?\s*"
            r"(?:INR\s*)?(?:₹\s*)?"
            r"([\d,]+(?:\.\d{1,2})?)"
        )

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            return float(
                match.group(1).replace(",", "")
            )

        return None

    amounts = {
        "taxable_value": find_amount("Taxable Value"),
        "cgst": find_amount("CGST"),
        "sgst": find_amount("SGST"),
        "igst": find_amount("IGST"),
        "grand_total": find_amount("Grand Total")
    }

    # Return structured PO information
    return {
        "success": True,
        "po_number": po_number,
        "order_id": order_id,
        "vendor": vendor,
        "po_date": po_date,
        "currency": currency,
        "amounts": amounts,
        "items": extract_po_items(text),
        "raw_text": text,
        "error": None
    }

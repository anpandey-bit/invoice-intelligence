
def validate_invoice_quantities(invoice_items, po_items):
    """
    Compare invoice quantities against PO quantities.
    """

    results = []

    for invoice_item in invoice_items:
        description = invoice_item.get("description", "").lower()

        matching_po = next(
            (
                item for item in po_items
                if item.get("description", "").lower() == description
            ),
            None
        )

        if not matching_po:
            results.append({
                "description": description,
                "status": "item_not_in_po",
                "reason": "Invoice item was not found in the purchase order."
            })
            continue

        invoice_qty = float(invoice_item["quantity"])
        po_qty = float(matching_po["quantity"])

        if invoice_qty < po_qty:
            status = "partial_invoice"
            reason = "Invoice quantity is lower than the PO quantity."

        elif invoice_qty > po_qty:
            status = "overbilling"
            reason = "Invoice quantity exceeds the PO quantity."

        else:
            status = "matched"
            reason = "Invoice quantity matches the PO quantity."

        results.append({
            "description": invoice_item["description"],
            "invoice_quantity": invoice_qty,
            "po_quantity": po_qty,
            "status": status,
            "reason": reason
        })

    return results

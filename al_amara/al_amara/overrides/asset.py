"""
Override Asset doctype to make purchase receipt/invoice optional
"""
import frappe
from erpnext.assets.doctype.asset.asset import Asset as BaseAsset

class Asset(BaseAsset):
    def validate(self):
        # Set defaults before parent validation runs
        if not self.gross_purchase_amount:
            self.gross_purchase_amount = 0

        if not self.purchase_receipt and not self.purchase_invoice:
            self.is_existing_asset = 1

        # Temporarily patch mandatory fields
        for field in ["purchase_receipt", "purchase_invoice", "gross_purchase_amount"]:
            df = self.meta.get_field(field)
            if df:
                df.reqd = 0

        super().validate()

    def set_purchase_doc_row_item(self):
        if self.is_existing_asset or self.is_composite_asset:
            return
        self.purchase_amount = self.gross_purchase_amount
        purchase_doc = self.purchase_receipt or self.purchase_invoice
        if not purchase_doc:
            return
        super().set_purchase_doc_row_item()

    def validate_asset_values(self):
        """Override to skip gross_purchase_amount mandatory check"""
        if not self.gross_purchase_amount:
            self.gross_purchase_amount = 0
        super().validate_asset_values()

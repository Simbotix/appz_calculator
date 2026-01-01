import frappe
from frappe.model.document import Document


class ServerTier(Document):
    def before_save(self):
        # Auto-calculate yearly price (10 months = 2 free)
        if self.monthly_price:
            self.yearly_price = self.monthly_price * 10

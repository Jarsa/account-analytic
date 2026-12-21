# Copyright 2026 Jarsa
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, models


class AccountAnalyticLine(models.Model):
    _inherit = "account.analytic.line"

    @api.model
    def fields_get(self, allfields=None, attributes=None):
        fields = super().fields_get(allfields, attributes)
        if not self.env.context.get("studio") and self.env[
            "account.analytic.plan"
        ].has_access("read"):
            # Editing the distribution rewrites the plan columns
            for fname in [*self._get_plan_fnames(), "analytic_distribution"]:
                if "readonly" in fields.get(fname, {}):
                    fields[fname]["readonly"] = True
        return fields

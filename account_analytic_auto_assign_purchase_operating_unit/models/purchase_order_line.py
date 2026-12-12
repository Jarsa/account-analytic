# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, models


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    @api.depends("order_id.operating_unit_id")
    def _compute_analytic_distribution(self):  # pylint: disable=missing-return
        # One super() call per operating unit: the distribution models read
        # it from the context.
        for unit, lines in self.grouped(
            lambda line: line.order_id.operating_unit_id
        ).items():
            super(
                PurchaseOrderLine,
                lines.with_context(auto_assign_operating_unit_id=unit.id),
            )._compute_analytic_distribution()

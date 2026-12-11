# Copyright 2026 Jarsa (https://www.jarsa.com/)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestAccountMoveUpdateAnalytic(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.group_ids += cls.env.ref("analytic.group_analytic_accounting")
        cls.plan = plan = cls.env["account.analytic.plan"].create({"name": "Test Plan"})
        cls.analytic_a, cls.analytic_b = cls.env["account.analytic.account"].create(
            [
                {"name": "Analytic A", "plan_id": plan.id},
                {"name": "Analytic B", "plan_id": plan.id},
            ]
        )
        cls.wizard_model = cls.env["account.move.update.analytic.wizard"]

    def _post_invoice_with(self, analytic):
        invoice = self._create_invoice_one_line(
            price_unit=100.0, product_id=self.product_a, tax_ids=[]
        )
        invoice.invoice_line_ids.analytic_distribution = {str(analytic.id): 100}
        invoice.action_post()
        return invoice

    def test_update_posted_invoice_line(self):
        invoice = self._post_invoice_with(self.analytic_a)
        line = invoice.invoice_line_ids
        wizard = self.wizard_model.with_context(
            active_model="account.move.line", active_id=line.id
        ).create({})
        self.assertEqual(wizard.line_id, line)
        self.assertEqual(wizard.amount, 100.0)
        self.assertEqual(
            wizard.current_analytic_distribution, {str(self.analytic_a.id): 100}
        )
        self.assertEqual(wizard.analytic_distribution, {str(self.analytic_a.id): 100})
        wizard.analytic_distribution = {str(self.analytic_b.id): 100}
        wizard.update_analytic_lines()
        self.assertEqual(invoice.state, "posted")
        self.assertEqual(line.analytic_distribution, {str(self.analytic_b.id): 100})
        self.assertEqual(
            line.analytic_line_ids.analytic_distribution,
            {str(self.analytic_b.id): 100},
        )
        self.assertEqual(line.analytic_line_ids.amount, 100.0)

    def test_update_several_invoices_from_server_action(self):
        invoices = self._post_invoice_with(self.analytic_a) | self._post_invoice_with(
            self.analytic_a
        )
        action = (
            self.env.ref(
                "account_move_update_analytic.action_view_account_move_update_analytic_full"
            )
            .with_context(active_model="account.move", active_ids=invoices.ids)
            .run()
        )
        self.assertEqual(action["res_model"], "account.move.update.analytic.wizard")
        wizard = self.wizard_model.with_context(
            active_model="account.move", active_ids=invoices.ids
        ).create({})
        self.assertFalse(wizard.line_id)
        self.assertEqual(wizard.move_type, "out_invoice")
        wizard.analytic_distribution = {str(self.analytic_b.id): 100}
        wizard.update_analytic_lines()
        lines = invoices.invoice_line_ids
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertEqual(line.analytic_distribution, {str(self.analytic_b.id): 100})
            self.assertEqual(
                line.analytic_line_ids.analytic_distribution,
                {str(self.analytic_b.id): 100},
            )

    def test_mandatory_plan_requires_full_distribution(self):
        invoice = self._post_invoice_with(self.analytic_a)
        line = invoice.invoice_line_ids
        self.plan.default_applicability = "mandatory"
        wizard = self.wizard_model.with_context(
            active_model="account.move.line", active_id=line.id
        ).create({})
        wizard.analytic_distribution = {str(self.analytic_b.id): 50}
        with self.assertRaises(ValidationError):
            wizard.update_analytic_lines()
        self.assertEqual(line.analytic_distribution, {str(self.analytic_a.id): 100})

    def test_user_without_analytic_group_is_denied(self):
        invoice = self._post_invoice_with(self.analytic_a)
        user = self.env["res.users"].create(
            {
                "name": "No Analytic",
                "login": "no_analytic",
                "group_ids": [
                    Command.set([self.env.ref("account.group_account_invoice").id])
                ],
            }
        )
        self.assertFalse(user.has_group("analytic.group_analytic_accounting"))
        action = self.env.ref(
            "account_move_update_analytic.action_view_account_move_update_analytic_full"
        )
        with self.assertRaises(AccessError):
            action.with_user(user).with_context(
                active_model="account.move", active_ids=invoice.ids
            ).run()
        with self.assertRaises(AccessError):
            self.wizard_model.with_user(user).with_context(
                active_model="account.move.line",
                active_id=invoice.invoice_line_ids.id,
            ).create({})

# Copyright 2026 Jarsa
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from lxml import etree

from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestAccountAnalyticLineReadonly(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        plan = cls.env["account.analytic.plan"].create({"name": "Second Plan"})
        cls.plan_fname = plan._column_name()
        cls.locked_fnames = {"account_id", cls.plan_fname, "analytic_distribution"}
        cls.user = new_test_user(
            cls.env,
            login="analytic_readonly_accountant",
            groups="account.group_account_user,analytic.group_analytic_accounting",
        )
        cls.lines = cls.env["account.analytic.line"].with_user(cls.user)

    def _get_editable_fields(self, view_xmlid, view_type):
        """Fields of the view that the web client lets the user edit: the
        attribute of the node wins over the definition of the field."""
        view_id = self.env.ref(view_xmlid).id
        res = self.lines.get_views([(view_id, view_type)])
        fields = res["models"]["account.analytic.line"]["fields"]
        nodes = etree.fromstring(res["views"][view_type]["arch"]).findall(".//field")
        names = {node.get("name") for node in nodes}
        editable = {
            node.get("name")
            for node in nodes
            if node.get("readonly", str(fields[node.get("name")]["readonly"]))
            not in ("1", "True")
        }
        return names, editable

    def test_form_all_fields_readonly(self):
        names, editable = self._get_editable_fields(
            "analytic.view_account_analytic_line_form", "form"
        )
        self.assertLessEqual(
            {"name", "account_id", self.plan_fname, "general_account_id"}, names
        )
        self.assertFalse(editable)

    def test_list_analytic_accounts_readonly(self):
        names, editable = self._get_editable_fields(
            "analytic.view_account_analytic_line_tree", "list"
        )
        self.assertLessEqual(self.locked_fnames, names)
        self.assertFalse(self.locked_fnames & editable)
        # Only the analytic accounts are locked in the list
        self.assertIn("name", editable)

    def test_fields_get(self):
        fields = self.lines.fields_get()
        for fname in self.locked_fnames:
            self.assertTrue(fields[fname]["readonly"], fname)
        self.assertFalse(fields["name"]["readonly"])
        # The definition set by Odoo is kept
        self.assertEqual(fields[self.plan_fname]["string"], "Second Plan")

    def test_fields_get_requested_fields_and_attributes(self):
        fields = self.lines.fields_get([self.plan_fname], ["readonly"])
        self.assertEqual(set(fields), {self.plan_fname})
        self.assertTrue(fields[self.plan_fname]["readonly"])
        fields = self.lines.fields_get(attributes=["type"])
        for fname in self.locked_fnames:
            self.assertNotIn("readonly", fields[fname])

    def test_fields_get_studio(self):
        fields = self.lines.with_context(studio=True).fields_get()
        for fname in self.locked_fnames:
            self.assertFalse(fields[fname]["readonly"], fname)

    def test_fields_get_without_plan_access(self):
        user = new_test_user(
            self.env,
            login="analytic_readonly_billing",
            groups="account.group_account_invoice",
        )
        self.assertFalse(
            self.env["account.analytic.plan"].with_user(user).has_access("read")
        )
        fields = self.env["account.analytic.line"].with_user(user).fields_get()
        self.assertFalse(fields["account_id"]["readonly"])

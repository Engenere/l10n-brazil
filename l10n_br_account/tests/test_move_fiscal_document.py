# Copyright 2026 Engenere.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl-3.0.html).

from odoo import Command
from odoo.tests import TransactionCase
from odoo.tests.common import Form, tagged


@tagged("post_install", "-at_install")
class TestMoveFiscalDocument(TransactionCase):
    """An invoice creates and edits its fiscal document through the fields it
    declares over fiscal_document_id."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.ref("l10n_br_base.empresa_lucro_presumido")
        cls.env = cls.env(
            context=dict(
                cls.env.context,
                allowed_company_ids=cls.company.ids,
                tracking_disable=True,
            )
        )
        cls.Move = cls.env["account.move"].with_context(default_move_type="out_invoice")
        cls.partner = cls.env.ref("l10n_br_base.res_partner_cliente5_pe")
        cls.product = cls.env.ref("product.product_product_7")
        cls.document_type = cls.env.ref("l10n_br_fiscal.document_55")
        cls.operation = cls.env.ref("l10n_br_fiscal.fo_venda")
        cls.operation_line = cls.env.ref("l10n_br_fiscal.fo_venda_revenda")
        cls.plain_vals = {"move_type": "out_invoice", "partner_id": cls.partner.id}
        cls.fiscal_vals = dict(
            cls.plain_vals,
            document_type_id=cls.document_type.id,
            document_serie_id=cls.env.ref(
                "l10n_br_fiscal.empresa_lc_document_55_serie_1"
            ).id,
            fiscal_operation_id=cls.operation.id,
            ind_final="1",
        )

    def _line_command(self):
        return Command.create(
            {
                "product_id": self.product.id,
                "quantity": 2,
                "price_unit": 42,
                "fiscal_operation_id": self.operation.id,
                "fiscal_operation_line_id": self.operation_line.id,
            }
        )

    def test_fiscal_fields_declared_on_the_move(self):
        """A field added to the fiscal document mixin in l10n_br_fiscal has to
        be declared on the invoice too, in account_move_fiscal.py."""
        move_fields = self.env["account.move"]._fields
        mixin_fields = self.env["l10n_br_fiscal.document.mixin"]._fields
        self.assertFalse(
            [
                name
                for name, field in mixin_fields.items()
                if name not in move_fields and "l10n_br_fiscal" in field._modules
            ]
        )

    def test_batch_with_plain_and_fiscal_moves(self):
        """Each move of a batch gets its own fiscal document, or none."""
        plain, fiscal = self.Move.create(
            [
                self.plain_vals,
                dict(self.fiscal_vals, invoice_line_ids=[self._line_command()]),
            ]
        )
        self.assertFalse(plain.fiscal_document_id)
        self.assertFalse(plain.document_type_id)
        self.assertEqual(fiscal.document_type_id, self.document_type)
        self.assertEqual(fiscal.fiscal_document_id.move_ids, fiscal)
        self.assertEqual(fiscal.fiscal_document_id.partner_id, self.partner)
        self.assertEqual(
            fiscal.invoice_line_ids.fiscal_document_line_id.document_id,
            fiscal.fiscal_document_id,
        )

    def test_fiscal_defaults_from_the_context(self):
        move = self.Move.with_context(
            default_document_type_id=self.document_type.id,
            default_fiscal_operation_id=self.operation.id,
        ).create(self.plain_vals)
        document = move.fiscal_document_id
        self.assertEqual(document.document_type_id, self.document_type)
        self.assertEqual(document.fiscal_operation_id, self.operation)

    def test_write_and_copy(self):
        plain, fiscal = self.Move.create([self.plain_vals, self.fiscal_vals])
        (plain | fiscal).write(
            {"ind_pres": "2", "manual_customer_additional_data": "Note"}
        )
        self.env.invalidate_all()
        self.assertFalse(plain.fiscal_document_id)
        self.assertEqual(fiscal.fiscal_document_id.ind_pres, "2")
        self.assertEqual(
            fiscal.fiscal_document_id.manual_customer_additional_data, "Note"
        )
        copy = fiscal.copy()
        self.assertTrue(copy.fiscal_document_id)
        self.assertNotEqual(copy.fiscal_document_id, fiscal.fiscal_document_id)
        self.assertEqual(copy.document_type_id, self.document_type)
        self.assertEqual(copy.fiscal_operation_id, self.operation)
        self.assertEqual(copy.ind_pres, "2")

    def test_search_move_without_fiscal_document(self):
        """An empty fiscal field also matches the moves without fiscal document."""
        plain, fiscal = moves = self.Move.create([self.plain_vals, self.fiscal_vals])
        domain = [("id", "in", moves.ids)]
        search = self.env["account.move"].search
        self.assertEqual(search(domain + [("document_type_id", "=", False)]), plain)
        self.assertEqual(search(domain + [("document_type_id", "!=", False)]), fiscal)
        self.assertEqual(
            search(domain + [("document_type_id", "=", self.document_type.id)]), fiscal
        )
        self.assertEqual(
            search(domain + [("document_type_id", "!=", self.document_type.id)]), plain
        )

    def test_order_and_group_by_document_fields(self):
        """The number, the type, the state and the operation of the fiscal
        document are also columns of the invoice."""
        plain, first = self.Move.create([self.plain_vals, self.fiscal_vals])
        second = self.Move.create(self.fiscal_vals)
        first.fiscal_document_id.document_number = "20"
        second.fiscal_document_id.document_number = "10"
        Move = self.env["account.move"]
        domain = [("id", "in", (plain | first | second).ids)]
        self.assertEqual(
            Move.search(
                domain + [("document_number", "!=", False)], order="document_number"
            ),
            second + first,
        )
        groups = Move.read_group(domain, ["document_type_id"], ["document_type_id"])
        self.assertEqual(
            {
                group["document_type_id"] and group["document_type_id"][0]: group[
                    "document_type_id_count"
                ]
                for group in groups
            },
            {self.document_type.id: 2, False: 1},
        )

    def test_fiscal_value_needs_a_fiscal_document(self):
        """Written on a move without fiscal document, a fiscal value is not
        kept: the move would look like a fiscal one."""
        plain = self.Move.create(self.plain_vals)
        plain.write({"fiscal_operation_id": self.operation.id, "ref": "Kept"})
        self.env.invalidate_all()
        self.assertFalse(plain.fiscal_operation_id)
        self.assertEqual(plain.ref, "Kept")

    def test_form_new_invoice(self):
        """The form works on a fiscal document that only exists when saved."""
        move_form = Form(self.Move)
        move_form.partner_id = self.partner
        move_form.document_type_id = self.document_type
        move_form.fiscal_operation_id = self.operation
        # computed by the fiscal document from the document type
        self.assertTrue(move_form.document_serie_id)
        with move_form.invoice_line_ids.new() as line_form:
            line_form.product_id = self.product
        move = move_form.save()
        document = move.fiscal_document_id
        self.assertEqual(document.document_type_id, self.document_type)
        self.assertEqual(document.document_serie_id, move.document_serie_id)
        self.assertEqual(document.partner_id, self.partner)
        self.assertEqual(
            move.invoice_line_ids.fiscal_document_line_id.document_id, document
        )

    def test_form_leaves_saved_fiscal_document_until_saved(self):
        move = self.Move.create(self.fiscal_vals)
        document = move.fiscal_document_id
        self.assertEqual(document.ind_final, "1")
        move_form = Form(move)
        move_form.ind_final = "0"
        self.env.invalidate_all()
        self.assertEqual(document.ind_final, "1")
        move_form.save()
        self.assertEqual(document.ind_final, "0")

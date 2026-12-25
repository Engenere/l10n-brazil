# Copyright 2026 Engenere.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl-3.0.html).

from odoo import Command
from odoo.tests import TransactionCase
from odoo.tests.common import Form, tagged

from odoo.addons.l10n_br_fiscal.constants.issqn import ISSQN_INCENTIVE_DEFAULT


@tagged("post_install", "-at_install")
class TestMoveLineFiscalItem(TransactionCase):
    """An invoice line and its fiscal item hold the same product, description,
    quantity, unit and price, whatever the path that created or changed the
    line."""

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
        cls.partner = cls.env.ref("l10n_br_base.res_partner_cliente5_pe")
        cls.product = cls.env.ref("product.product_product_7")
        cls.other_product = cls.env.ref("product.product_product_8")
        cls.operation = cls.env.ref("l10n_br_fiscal.fo_venda")
        cls.operation_line = cls.env.ref("l10n_br_fiscal.fo_venda_revenda")
        cls.move_vals = {
            "move_type": "out_invoice",
            "partner_id": cls.partner.id,
            "document_type_id": cls.env.ref("l10n_br_fiscal.document_55").id,
            "document_serie_id": cls.env.ref(
                "l10n_br_fiscal.empresa_lc_document_55_serie_1"
            ).id,
            "fiscal_operation_id": cls.operation.id,
            "ind_final": "1",
        }

    @classmethod
    def _line_vals(cls, price_unit, quantity=1, with_operation_line=True):
        vals = {
            "product_id": cls.product.id,
            "product_uom_id": cls.product.uom_id.id,
            "uom_id": cls.product.uom_id.id,
            "quantity": quantity,
            "price_unit": price_unit,
            "fiscal_operation_id": cls.operation.id,
        }
        if with_operation_line:
            vals["fiscal_operation_line_id"] = cls.operation_line.id
        return vals

    @classmethod
    def _create_move(cls, *lines_vals):
        return (
            cls.env["account.move"]
            .with_context(default_move_type="out_invoice")
            .create(
                dict(
                    cls.move_vals,
                    invoice_line_ids=[Command.create(vals) for vals in lines_vals],
                )
            )
        )

    def assertSameAsFiscalItem(self, lines):
        self.env.invalidate_all()
        for line in lines:
            item = line.fiscal_document_line_id
            self.assertEqual(item.account_line_ids, line)
            self.assertEqual(item.document_id, line.move_id.fiscal_document_id)
            self.assertEqual(item.product_id, line.product_id)
            self.assertEqual(item.name, line.name)
            self.assertEqual(item.uom_id, line.product_uom_id)
            self.assertEqual(item.quantity, line.quantity)
            self.assertEqual(item.price_unit, line.price_unit)
        moves = lines.move_id
        for move in moves:
            self.assertEqual(move.fiscal_line_ids, lines.fiscal_document_line_id)
            self.assertTrue(
                move.currency_id.is_zero(sum(move.line_ids.mapped("balance")))
            )

    def test_fiscal_fields_declared_on_the_line(self):
        """A field added to the fiscal line mixin has to be declared on the
        invoice line too, in account_move_line_fiscal.py: the fiscal view shown
        in the invoice line form reads it there."""
        line_fields = self.env["account.move.line"]._fields
        mixin_fields = self.env["l10n_br_fiscal.document.line.mixin"]._fields
        self.assertFalse([name for name in mixin_fields if name not in line_fields])

    def test_batch_with_note_and_line_without_operation_line(self):
        """Only product lines with a fiscal operation get a fiscal item, each
        its own, and the lines come back in the order they were given."""
        move = self._create_move(
            {"display_type": "line_note", "name": "Note"},
            self._line_vals(42, with_operation_line=False),
            self._line_vals(43),
        )
        note, first, second = move.invoice_line_ids
        self.assertEqual(note.display_type, "line_note")
        self.assertFalse(note.fiscal_document_line_id)
        self.assertEqual(first.price_unit, 42)
        self.assertEqual(second.price_unit, 43)
        self.assertSameAsFiscalItem(first + second)

    def test_entry_without_fiscal_document(self):
        move = self._create_move(self._line_vals(42))
        account = move.invoice_line_ids.account_id
        journal = self.env["account.journal"].search(
            [("company_id", "=", self.company.id), ("type", "=", "general")], limit=1
        )
        entry = self.env["account.move"].create(
            {
                "move_type": "entry",
                "journal_id": journal.id,
                "line_ids": [
                    Command.create({"account_id": account.id, "debit": 100}),
                    Command.create({"account_id": account.id, "credit": 100}),
                ],
            }
        )
        entry.action_post()
        self.assertEqual(entry.state, "posted")
        self.assertFalse(entry.fiscal_document_id)
        self.assertFalse(entry.line_ids.fiscal_document_line_id)

    def test_create_with_product_only(self):
        """What Odoo fills in by itself for the product reaches the fiscal item."""
        move = self._create_move(
            {
                "product_id": self.product.id,
                "fiscal_operation_id": self.operation.id,
                "fiscal_operation_line_id": self.operation_line.id,
            }
        )
        line = move.invoice_line_ids
        self.assertEqual(line.quantity, 1)
        self.assertEqual(line.price_unit, self.product.lst_price)
        self.assertSameAsFiscalItem(line)
        self.assertEqual(move.amount_total, self.product.lst_price)

    def test_change_product_alone(self):
        """What Odoo computes for the new product reaches the fiscal item."""
        move = self._create_move(self._line_vals(42, quantity=2))
        line = move.invoice_line_ids
        line.write({"product_id": self.other_product.id})
        self.assertEqual(line.price_unit, self.other_product.lst_price)
        self.assertSameAsFiscalItem(line)
        self.assertEqual(move.amount_total, 2 * self.other_product.lst_price)

    def test_change_product_of_several_lines(self):
        move = self._create_move(self._line_vals(42), self._line_vals(43, quantity=3))
        lines = move.invoice_line_ids
        lines.write({"product_id": self.other_product.id})
        self.assertEqual(lines.mapped("price_unit"), [self.other_product.lst_price] * 2)
        self.assertSameAsFiscalItem(lines)

    def test_change_product_with_price(self):
        """A price given along with the product is kept."""
        move = self._create_move(self._line_vals(42))
        line = move.invoice_line_ids
        line.write({"product_id": self.other_product.id, "price_unit": 58})
        self.assertEqual(line.price_unit, 58)
        self.assertSameAsFiscalItem(line)

    def test_change_unit(self):
        """The price Odoo computes for the new unit reaches the fiscal item."""
        move = self._create_move(self._line_vals(42))
        line = move.invoice_line_ids
        dozen = self.env.ref("uom.product_uom_dozen")
        line.write({"product_uom_id": dozen.id})
        self.assertEqual(line.product_uom_id, dozen)
        self.assertAlmostEqual(line.price_unit, 12 * self.product.lst_price)
        self.assertSameAsFiscalItem(line)
        self.assertAlmostEqual(move.amount_total, 12 * self.product.lst_price)

    def test_change_quantity_and_price(self):
        move = self._create_move(self._line_vals(42))
        line = move.invoice_line_ids
        line.write({"quantity": 5, "price_unit": 10})
        self.assertSameAsFiscalItem(line)
        self.assertEqual(move.amount_total, 50)

    def test_line_without_label(self):
        """The fiscal item of a line without label has the name of its product."""
        move = self._create_move(self._line_vals(42))
        line = move.invoice_line_ids
        item = line.fiscal_document_line_id
        line.name = "Label of the line"
        self.assertEqual(item.name, "Label of the line")
        line.name = False
        self.assertEqual(item.name, self.product.display_name)

    def test_copy(self):
        """The copy gets fiscal items of its own, in the same order."""
        move = self._create_move(
            {"display_type": "line_note", "name": "Note"},
            self._line_vals(42, quantity=2),
            self._line_vals(43),
        )
        copy = move.copy()
        self.assertNotEqual(copy.fiscal_document_id, move.fiscal_document_id)
        self.assertFalse(
            copy.invoice_line_ids.fiscal_document_line_id
            & move.invoice_line_ids.fiscal_document_line_id
        )
        self.assertEqual(
            copy.invoice_line_ids.mapped("display_type"),
            move.invoice_line_ids.mapped("display_type"),
        )
        self.assertEqual(
            copy.invoice_line_ids.mapped("price_unit"),
            move.invoice_line_ids.mapped("price_unit"),
        )
        lines = copy.invoice_line_ids.filtered(
            lambda line: line.display_type == "product"
        )
        self.assertSameAsFiscalItem(lines)
        self.assertEqual(lines.mapped("cfop_id"), move.invoice_line_ids.cfop_id)
        self.assertEqual(copy.amount_total, move.amount_total)

    def test_refund(self):
        """The refund gets fiscal items of its own, with the return operation."""
        move = self._create_move(self._line_vals(42, quantity=2), self._line_vals(43))
        move.action_post()
        refund = move._reverse_moves([{"invoice_date": move.invoice_date}])
        lines = refund.invoice_line_ids
        self.assertFalse(
            lines.fiscal_document_line_id
            & move.invoice_line_ids.fiscal_document_line_id
        )
        self.assertEqual(
            lines.fiscal_operation_id, self.operation.return_fiscal_operation_id
        )
        self.assertEqual(lines.mapped("price_unit"), [42, 43])
        self.assertSameAsFiscalItem(lines)
        self.assertEqual(refund.amount_untaxed, move.amount_untaxed)

    def test_search_line_without_fiscal_item(self):
        """A line without fiscal item is found as one with empty fiscal fields."""
        move = self._create_move(
            {"display_type": "line_note", "name": "Note"}, self._line_vals(42)
        )
        note = move.invoice_line_ids.filtered(
            lambda line: line.display_type == "line_note"
        )
        product_line = move.invoice_line_ids - note
        cfops = product_line.cfop_id.ids
        operation = self.operation.id

        def search(*domain):
            return self.env["account.move.line"].search(
                [("id", "in", move.invoice_line_ids.ids), *domain]
            )

        self.assertEqual(search(("fiscal_operation_id", "=", False)), note)
        self.assertEqual(search(("fiscal_operation_id", "!=", False)), product_line)
        self.assertEqual(search(("fiscal_operation_id", "=", operation)), product_line)
        self.assertEqual(search(("fiscal_operation_id", "!=", operation)), note)
        self.assertEqual(search("!", ("fiscal_operation_id", "=", operation)), note)
        self.assertEqual(search(("cfop_id", "in", cfops)), product_line)
        self.assertEqual(search(("cfop_id", "not in", cfops)), note)

    def test_form_shows_fiscal_amounts_before_saving(self):
        move = self._create_move(self._line_vals(42), self._line_vals(43))
        move_form = Form(move)
        with move_form.invoice_line_ids.edit(0) as line_form:
            line_form.quantity = 9
            self.assertEqual(line_form.fiscal_quantity, 9)
            self.assertEqual(line_form.icms_base, 9 * 42)
        move = move_form.save()
        self.assertSameAsFiscalItem(move.invoice_line_ids)
        self.assertEqual(move.amount_total, 9 * 42 + 43)

    def test_form_change_product(self):
        """The form shows the price of the new product, and the saved fiscal
        item only gets it when the invoice is saved."""
        move = self._create_move(self._line_vals(42))
        item = move.invoice_line_ids.fiscal_document_line_id
        move_form = Form(move)
        with move_form.invoice_line_ids.edit(0) as line_form:
            line_form.product_id = self.other_product
            self.assertEqual(line_form.price_unit, self.other_product.lst_price)
        self.env.invalidate_all()
        self.assertEqual(item.product_id, self.product)
        self.assertEqual(item.price_unit, 42)
        move = move_form.save()
        self.assertSameAsFiscalItem(move.invoice_line_ids)
        self.assertEqual(move.amount_total, self.other_product.lst_price)

    def test_form_leaves_saved_fiscal_item_until_saved(self):
        """Editing in the form only reaches the fiscal item when it is saved."""
        move = self._create_move(self._line_vals(42))
        item = move.invoice_line_ids.fiscal_document_line_id
        cfop = item.cfop_id
        other_cfop = self.env["l10n_br_fiscal.cfop"].search(
            [("type_in_out", "=", "out"), ("id", "!=", cfop.id)], limit=1
        )
        move_form = Form(move)
        with move_form.invoice_line_ids.edit(0) as line_form:
            line_form.quantity = 9
            line_form.cfop_id = other_cfop
            line_form.icms_value = 1
        self.env.invalidate_all()
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.cfop_id, cfop)
        self.assertNotEqual(item.icms_value, 1)
        move_form.save()
        self.assertEqual(item.quantity, 9)
        self.assertEqual(item.cfop_id, other_cfop)

    def test_form_new_line(self):
        move = self._create_move(self._line_vals(42))
        move_form = Form(move)
        with move_form.invoice_line_ids.new() as line_form:
            # the new line starts with the defaults of the fiscal item
            self.assertEqual(line_form.issqn_incentive, ISSQN_INCENTIVE_DEFAULT)
            line_form.product_id = self.other_product
            line_form.fiscal_operation_line_id = self.operation_line
            line_form.quantity = 3
        move = move_form.save()
        self.assertEqual(len(move.invoice_line_ids), 2)
        self.assertEqual(
            move.invoice_line_ids[-1].issqn_incentive, ISSQN_INCENTIVE_DEFAULT
        )
        self.assertSameAsFiscalItem(move.invoice_line_ids)
        self.assertEqual(move.amount_total, 42 + 3 * self.other_product.lst_price)

    def test_item_partner_of_an_invoice_to_a_contact(self):
        """The item of a line created in the invoice form has the commercial
        partner, the item of a line created by code has the partner of the
        fiscal document."""
        contact = self.env["res.partner"].create(
            {"name": "Billing contact", "parent_id": self.partner.id, "type": "invoice"}
        )
        Move = self.env["account.move"].with_context(default_move_type="out_invoice")
        move = Move.create(
            dict(
                self.move_vals,
                partner_id=contact.id,
                invoice_line_ids=[Command.create(self._line_vals(42))],
            )
        )
        item = move.invoice_line_ids.fiscal_document_line_id
        self.assertEqual(item.partner_id, contact)

        move_form = Form(Move)
        move_form.partner_id = contact
        move_form.document_type_id = self.env.ref("l10n_br_fiscal.document_55")
        move_form.fiscal_operation_id = self.operation
        with move_form.invoice_line_ids.new() as line_form:
            line_form.product_id = self.product
        item = move_form.save().invoice_line_ids.fiscal_document_line_id
        self.assertEqual(item.partner_id, self.partner)
        self.assertEqual(item.company_id, self.company)

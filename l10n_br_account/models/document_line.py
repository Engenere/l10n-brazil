# Copyright (C) 2021 - TODAY Gabriel Cardoso de Faria - Kmee
# Copyright (C) 2023 - TODAY Raphaël Valyi - Akretion
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import api, fields, models
from odoo.tools import float_compare


class FiscalDocumentLine(models.Model):
    _inherit = "l10n_br_fiscal.document.line"

    account_line_ids = fields.One2many(
        comodel_name="account.move.line",
        inverse_name="fiscal_document_line_id",
        string="Invoice Lines",
    )

    move_id = fields.Many2one(
        comodel_name="account.move",
        related="account_line_ids.move_id",
        store=True,
        precompute=True,
        string="Invoice",
    )

    document_id = fields.Many2one(
        comodel_name="l10n_br_fiscal.document",
        string="Fiscal Document",
        compute="_compute_document_id",
        store=True,
        readonly=False,
        precompute=True,
        index=True,
        check_company=True,
        ondelete="cascade",
    )

    # -------------------------------------------------------------------------
    # PARTNER AND COMPANY GIVEN BY THE INVOICE LINE
    # -------------------------------------------------------------------------
    # The invoice form gives the partner and the company of a new line to its
    # fiscal item through these fields. The product, the name, the quantity and
    # the unit price of the item are written by the invoice line itself.

    proxy_company_id = fields.Many2one(
        related="document_id.company_id",
        comodel_name="res.company",
        string="Company (proxy)",
        help="Technical Field.",
        readonly=False,
        store=True,
        precompute=True,
    )
    proxy_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Partner (proxy)",
        help="Technical Field.",
    )

    company_id = fields.Many2one(
        related="proxy_company_id",
        comodel_name="res.company",
        string="Company",
        store=True,
        readonly=False,
        precompute=True,
    )
    uom_id = fields.Many2one(inverse="_inverse_uom_id")

    # Do not depend on `document_id.partner_id`, the inverse is taking care of that
    @api.depends("proxy_partner_id")
    def _compute_partner_id(self):
        for line in self:
            line.partner_id = line.proxy_partner_id or line.document_id.partner_id

    def _compute_price_unit_fiscal(self):  # pylint: disable=missing-return
        # the invoice line gives the price of its fiscal item
        lines_from_fiscal = self - self._records_from_account()
        if lines_from_fiscal:
            super(FiscalDocumentLine, lines_from_fiscal)._compute_price_unit_fiscal()

    def _records_from_account(self):
        account_flag = self._context.get("create_from_account")
        return self.filtered(lambda r: r.account_line_ids or account_flag)

    @api.depends("move_id.fiscal_document_id")
    def _compute_document_id(self):
        """
        Ensures that the `document_id` field is updated even when the document line is
        a new record (NewId) and has not yet been saved.
        """
        for line in self:
            is_draft = line.id != line._origin.id
            if (
                is_draft
                and line.move_id
                and line.move_id.fiscal_document_id
                and not line.document_id
            ):
                line.document_id = line.move_id.fiscal_document_id

    @api.onchange("product_id")
    def _inverse_product_id(self):
        for line in self:
            for aml in line.account_line_ids:
                if aml.product_id != line.product_id:
                    aml.product_id = line.product_id.id

    @api.onchange("name")
    def _inverse_name(self):
        for line in self:
            for aml in line.account_line_ids:
                if aml.name != line.name:
                    aml.name = line.name

    @api.onchange("quantity")
    def _inverse_quantity(self):
        for line in self:
            for aml in line.account_line_ids:
                if (
                    float_compare(
                        aml.quantity,
                        line.quantity,
                        self.env["decimal.precision"].precision_get(
                            "Product Unit of Measure"
                        ),
                    )
                    != 0
                ):
                    aml.quantity = line.quantity

    @api.onchange("price_unit")
    def _inverse_price_unit(self):
        for line in self:
            for aml in line.account_line_ids:
                if (
                    aml.currency_id.compare_amounts(aml.price_unit, line.price_unit)
                    != 0
                ):
                    aml.price_unit = line.price_unit

    @api.onchange("uom_id")
    def _inverse_uom_id(self):
        for line in self:
            for aml in line.account_line_ids:
                if aml.product_uom_id != line.uom_id:
                    aml.product_uom_id = line.uom_id

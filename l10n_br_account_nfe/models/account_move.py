# Copyright 2025-TODAY Akretion - Raphaẽl Valyi <raphael.valyi@akretion.com.br>
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import fields, models
from odoo.tools import frozendict


class AccountMove(models.Model):
    _inherit = "account.move"

    # fields of the NF-e read through the invoice
    nfe40_autXML = fields.One2many(
        related="fiscal_document_id.nfe40_autXML", related_sudo=False, readonly=False
    )
    nfe40_detPag = fields.One2many(
        related="fiscal_document_id.nfe40_detPag", related_sudo=False, readonly=False
    )
    nfe40_dup = fields.One2many(
        related="fiscal_document_id.nfe40_dup", related_sudo=False, readonly=False
    )
    nfe40_vDesc = fields.Monetary(
        related="fiscal_document_id.nfe40_vDesc", related_sudo=False
    )
    nfe40_vIPI = fields.Monetary(
        related="fiscal_document_id.nfe40_vIPI", related_sudo=False
    )
    nfe40_vLiq = fields.Monetary(
        related="fiscal_document_id.nfe40_vLiq", related_sudo=False
    )
    nfe40_vNF = fields.Monetary(
        related="fiscal_document_id.nfe40_vNF", related_sudo=False
    )
    nfe40_vOrig = fields.Monetary(
        related="fiscal_document_id.nfe40_vOrig", related_sudo=False
    )
    nfe40_vProd = fields.Monetary(
        related="fiscal_document_id.nfe40_vProd", related_sudo=False
    )
    nfe40_vRetCOFINS = fields.Monetary(
        related="fiscal_document_id.nfe40_vRetCOFINS", related_sudo=False
    )
    nfe40_vRetPIS = fields.Monetary(
        related="fiscal_document_id.nfe40_vRetPIS", related_sudo=False
    )

    def _compute_imported_terms(self):
        res = super()._compute_imported_terms()
        if not self.imported_document or len(self.invoice_line_ids) < len(
            self.fiscal_document_id.fiscal_line_ids
        ):
            return res

        # nfe.40.dup is limited to the NF-e groups. Saving an imported bill
        # recomputes payment terms for accounting users who are not in them.
        document = self.fiscal_document_id.sudo()
        document._compute_nfe40_dup()
        for dup in document.nfe40_dup:
            key = frozendict(
                {
                    "move_id": self.id,
                    "date_maturity": dup.nfe40_dVenc,
                    "discount_date": False,
                    "discount_percentage": 0,
                }
            )
            if key not in self.needed_terms:
                self.needed_terms[key] = {
                    "balance": -dup.nfe40_vDup,
                    "amount_currency": -dup.nfe40_vDup,
                }
        return res

    def _reverse_moves(self, default_values_list=None, cancel=False):
        new_moves = super()._reverse_moves(
            default_values_list=default_values_list, cancel=cancel
        )
        if self.env.context.get("payment_mode_id"):
            payment_mode = self.env["account.payment.mode"].browse(
                self.env.context.get("payment_mode_id")
            )
            for move in new_moves:
                if move.company_id.country_id.code == "BR":
                    move.payment_mode_id = payment_mode

        return new_moves

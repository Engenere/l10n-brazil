# Copyright 2026 Engenere.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
"""Public fiscal fields on invoice lines. Storage belongs to the fiscal item."""

from odoo import fields, models


class AccountMoveLineFiscal(models.Model):
    _inherit = "account.move.line"

    nfe40_impostoDevol = fields.Many2one(
        related="fiscal_document_line_id.nfe40_impostoDevol", related_sudo=False
    )
    nfe40_nItemPed = fields.Char(
        related="fiscal_document_line_id.nfe40_nItemPed", related_sudo=False
    )
    nfe40_vDesc = fields.Monetary(
        related="fiscal_document_line_id.nfe40_vDesc", related_sudo=False
    )
    nfe40_vIPI = fields.Monetary(
        related="fiscal_document_line_id.nfe40_vIPI", related_sudo=False
    )
    nfe40_vProd = fields.Monetary(
        related="fiscal_document_line_id.nfe40_vProd", related_sudo=False
    )
    nfe40_xPed = fields.Char(
        related="fiscal_document_line_id.nfe40_xPed", related_sudo=False
    )

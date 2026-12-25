# Copyright 2026 Engenere.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
"""Public fiscal fields on invoice lines. Storage belongs to the fiscal item."""

from odoo import fields, models


def _item(field_type, name, readonly=False, copy=True):
    return field_type(
        related=f"fiscal_document_line_id.{name}",
        related_sudo=False,
        readonly=readonly,
        copy=copy,
        required=False,
    )


# pylint: disable=consider-merging-classes-inherited
class AccountMoveLineFiscal(models.Model):
    _inherit = "account.move.line"

    additional_data = _item(fields.Text, "additional_data")
    allow_csll_irpj = _item(
        fields.Boolean, "allow_csll_irpj", readonly=True, copy=False
    )
    amount_fiscal = _item(fields.Monetary, "amount_fiscal", readonly=True, copy=False)
    amount_rtc_not_included = _item(fields.Monetary, "amount_rtc_not_included")
    amount_tax_included = _item(fields.Monetary, "amount_tax_included")
    amount_tax_not_included = _item(fields.Monetary, "amount_tax_not_included")
    amount_tax_withholding = _item(fields.Monetary, "amount_tax_withholding")
    amount_taxed = _item(fields.Monetary, "amount_taxed", readonly=True, copy=False)
    cbs_base = _item(fields.Monetary, "cbs_base")
    cbs_base_type = _item(fields.Selection, "cbs_base_type")
    cbs_cst_code = _item(fields.Char, "cbs_cst_code", readonly=True, copy=False)
    cbs_cst_id = _item(fields.Many2one, "cbs_cst_id")
    cbs_percent = _item(fields.Float, "cbs_percent")
    cbs_reduction = _item(fields.Float, "cbs_reduction")
    cbs_tax_id = _item(fields.Many2one, "cbs_tax_id")
    cbs_value = _item(fields.Monetary, "cbs_value")
    cest_id = _item(fields.Many2one, "cest_id")
    cfop_destination = _item(
        fields.Selection, "cfop_destination", readonly=True, copy=False
    )
    cfop_id = _item(fields.Many2one, "cfop_id")
    city_taxation_code_id = _item(fields.Many2one, "city_taxation_code_id")
    cnae_id = _item(fields.Many2one, "cnae_id", copy=False)
    cofins_base = _item(fields.Monetary, "cofins_base")
    cofins_base_id = _item(fields.Many2one, "cofins_base_id")
    cofins_base_type = _item(fields.Selection, "cofins_base_type")
    cofins_credit_id = _item(fields.Many2one, "cofins_credit_id")
    cofins_cst_code = _item(fields.Char, "cofins_cst_code", readonly=True, copy=False)
    cofins_cst_id = _item(fields.Many2one, "cofins_cst_id")
    cofins_percent = _item(fields.Float, "cofins_percent")
    cofins_reduction = _item(fields.Float, "cofins_reduction")
    cofins_tax_id = _item(fields.Many2one, "cofins_tax_id")
    cofins_value = _item(fields.Monetary, "cofins_value")
    cofins_wh_base = _item(fields.Monetary, "cofins_wh_base")
    cofins_wh_base_type = _item(fields.Selection, "cofins_wh_base_type")
    cofins_wh_percent = _item(fields.Float, "cofins_wh_percent")
    cofins_wh_reduction = _item(fields.Float, "cofins_wh_reduction")
    cofins_wh_tax_id = _item(fields.Many2one, "cofins_wh_tax_id")
    cofins_wh_value = _item(fields.Monetary, "cofins_wh_value")
    cofinsst_base = _item(fields.Monetary, "cofinsst_base")
    cofinsst_base_type = _item(fields.Selection, "cofinsst_base_type")
    cofinsst_cst_code = _item(
        fields.Char, "cofinsst_cst_code", readonly=True, copy=False
    )
    cofinsst_cst_id = _item(fields.Many2one, "cofinsst_cst_id")
    cofinsst_percent = _item(fields.Float, "cofinsst_percent")
    cofinsst_reduction = _item(fields.Float, "cofinsst_reduction")
    cofinsst_tax_id = _item(fields.Many2one, "cofinsst_tax_id")
    cofinsst_value = _item(fields.Monetary, "cofinsst_value")
    comment_ids = _item(fields.Many2many, "comment_ids")
    csll_base = _item(fields.Monetary, "csll_base")
    csll_percent = _item(fields.Float, "csll_percent")
    csll_reduction = _item(fields.Float, "csll_reduction")
    csll_tax_id = _item(fields.Many2one, "csll_tax_id")
    csll_value = _item(fields.Monetary, "csll_value")
    csll_wh_base = _item(fields.Monetary, "csll_wh_base")
    csll_wh_percent = _item(fields.Float, "csll_wh_percent")
    csll_wh_reduction = _item(fields.Float, "csll_wh_reduction")
    csll_wh_tax_id = _item(fields.Many2one, "csll_wh_tax_id")
    csll_wh_value = _item(fields.Monetary, "csll_wh_value")
    cst_code_prefix_like = _item(
        fields.Char, "cst_code_prefix_like", readonly=True, copy=False
    )
    delivery_costs = _item(
        fields.Selection, "delivery_costs", readonly=True, copy=False
    )
    discount_value = _item(fields.Monetary, "discount_value")
    document_id = _item(fields.Many2one, "document_id")
    edoc_purpose = _item(fields.Selection, "edoc_purpose", readonly=True, copy=False)
    estimate_tax = _item(fields.Monetary, "estimate_tax")
    financial_discount_value = _item(
        fields.Monetary, "financial_discount_value", readonly=True, copy=False
    )
    financial_total = _item(
        fields.Monetary, "financial_total", readonly=True, copy=False
    )
    financial_total_gross = _item(
        fields.Monetary, "financial_total_gross", readonly=True, copy=False
    )
    fiscal_amount_tax = _item(
        fields.Monetary, "fiscal_amount_tax", readonly=True, copy=False
    )
    fiscal_amount_total = _item(
        fields.Monetary, "fiscal_amount_total", readonly=True, copy=False
    )
    fiscal_amount_untaxed = _item(
        fields.Monetary, "fiscal_amount_untaxed", readonly=True, copy=False
    )
    fiscal_genre_code = _item(
        fields.Char, "fiscal_genre_code", readonly=True, copy=False
    )
    fiscal_genre_id = _item(fields.Many2one, "fiscal_genre_id")
    fiscal_operation_id = _item(fields.Many2one, "fiscal_operation_id")
    fiscal_operation_line_id = _item(fields.Many2one, "fiscal_operation_line_id")
    fiscal_operation_type = _item(
        fields.Selection, "fiscal_operation_type", readonly=True, copy=False
    )
    fiscal_price = _item(fields.Float, "fiscal_price")
    fiscal_quantity = _item(fields.Float, "fiscal_quantity")
    fiscal_tax_ids = _item(fields.Many2many, "fiscal_tax_ids")
    fiscal_type = _item(fields.Selection, "fiscal_type")
    force_compute_delivery_costs_by_total = _item(
        fields.Boolean,
        "force_compute_delivery_costs_by_total",
        readonly=True,
        copy=False,
    )
    freight_value = _item(fields.Monetary, "freight_value")
    ibs_base = _item(fields.Monetary, "ibs_base")
    ibs_base_type = _item(fields.Selection, "ibs_base_type")
    ibs_cst_code = _item(fields.Char, "ibs_cst_code", readonly=True, copy=False)
    ibs_cst_id = _item(fields.Many2one, "ibs_cst_id")
    ibs_percent = _item(fields.Float, "ibs_percent")
    ibs_reduction = _item(fields.Float, "ibs_reduction")
    ibs_tax_id = _item(fields.Many2one, "ibs_tax_id")
    ibs_value = _item(fields.Monetary, "ibs_value")
    icms_base = _item(fields.Monetary, "icms_base")
    icms_base_type = _item(fields.Selection, "icms_base_type")
    icms_cst_code = _item(fields.Char, "icms_cst_code", readonly=True, copy=False)
    icms_cst_id = _item(fields.Many2one, "icms_cst_id")
    icms_destination_base = _item(fields.Monetary, "icms_destination_base")
    icms_destination_percent = _item(fields.Float, "icms_destination_percent")
    icms_destination_value = _item(fields.Monetary, "icms_destination_value")
    icms_effective_base = _item(fields.Monetary, "icms_effective_base")
    icms_effective_percent = _item(fields.Float, "icms_effective_percent")
    icms_effective_reduction = _item(fields.Float, "icms_effective_reduction")
    icms_effective_value = _item(fields.Monetary, "icms_effective_value")
    icms_origin = _item(fields.Selection, "icms_origin")
    icms_origin_percent = _item(fields.Float, "icms_origin_percent")
    icms_origin_value = _item(fields.Monetary, "icms_origin_value")
    icms_percent = _item(fields.Float, "icms_percent")
    icms_reduction = _item(fields.Float, "icms_reduction")
    icms_relief_id = _item(fields.Many2one, "icms_relief_id")
    icms_relief_type = _item(fields.Selection, "icms_relief_type")
    icms_relief_value = _item(fields.Monetary, "icms_relief_value")
    icms_sharing_percent = _item(fields.Float, "icms_sharing_percent")
    icms_substitute = _item(fields.Monetary, "icms_substitute")
    icms_tax_benefit_code = _item(
        fields.Char, "icms_tax_benefit_code", readonly=True, copy=False
    )
    icms_tax_benefit_id = _item(fields.Many2one, "icms_tax_benefit_id")
    icms_tax_id = _item(fields.Many2one, "icms_tax_id")
    icms_value = _item(fields.Monetary, "icms_value")
    icmsfcp_base = _item(fields.Monetary, "icmsfcp_base")
    icmsfcp_base_wh = _item(fields.Monetary, "icmsfcp_base_wh")
    icmsfcp_percent = _item(fields.Float, "icmsfcp_percent")
    icmsfcp_tax_id = _item(fields.Many2one, "icmsfcp_tax_id")
    icmsfcp_value = _item(fields.Monetary, "icmsfcp_value")
    icmsfcp_value_wh = _item(fields.Monetary, "icmsfcp_value_wh")
    icmsfcp_wh_percent = _item(fields.Float, "icmsfcp_wh_percent")
    icmsfcpst_base = _item(fields.Monetary, "icmsfcpst_base")
    icmsfcpst_percent = _item(fields.Float, "icmsfcpst_percent")
    icmsfcpst_tax_id = _item(fields.Many2one, "icmsfcpst_tax_id")
    icmsfcpst_value = _item(fields.Monetary, "icmsfcpst_value")
    icmssn_base = _item(fields.Monetary, "icmssn_base")
    icmssn_credit_value = _item(fields.Monetary, "icmssn_credit_value")
    icmssn_percent = _item(fields.Float, "icmssn_percent")
    icmssn_range_id = _item(fields.Many2one, "icmssn_range_id")
    icmssn_reduction = _item(fields.Monetary, "icmssn_reduction")
    icmssn_tax_id = _item(fields.Many2one, "icmssn_tax_id")
    icmsst_base = _item(fields.Monetary, "icmsst_base")
    icmsst_base_type = _item(fields.Selection, "icmsst_base_type")
    icmsst_mva_percent = _item(fields.Float, "icmsst_mva_percent")
    icmsst_percent = _item(fields.Float, "icmsst_percent")
    icmsst_reduction = _item(fields.Float, "icmsst_reduction")
    icmsst_tax_id = _item(fields.Many2one, "icmsst_tax_id")
    icmsst_value = _item(fields.Monetary, "icmsst_value")
    icmsst_wh_base = _item(fields.Monetary, "icmsst_wh_base")
    icmsst_wh_percent = _item(fields.Float, "icmsst_wh_percent")
    icmsst_wh_value = _item(fields.Monetary, "icmsst_wh_value")
    ii_base = _item(fields.Monetary, "ii_base")
    ii_customhouse_charges = _item(fields.Monetary, "ii_customhouse_charges")
    ii_iof_value = _item(fields.Monetary, "ii_iof_value")
    ii_percent = _item(fields.Float, "ii_percent")
    ii_tax_id = _item(fields.Many2one, "ii_tax_id")
    ii_value = _item(fields.Monetary, "ii_value")
    ind_final = _item(fields.Selection, "ind_final")
    inss_base = _item(fields.Monetary, "inss_base")
    inss_percent = _item(fields.Float, "inss_percent")
    inss_reduction = _item(fields.Float, "inss_reduction")
    inss_tax_id = _item(fields.Many2one, "inss_tax_id")
    inss_value = _item(fields.Monetary, "inss_value")
    inss_wh_base = _item(fields.Monetary, "inss_wh_base")
    inss_wh_percent = _item(fields.Float, "inss_wh_percent")
    inss_wh_reduction = _item(fields.Float, "inss_wh_reduction")
    inss_wh_tax_id = _item(fields.Many2one, "inss_wh_tax_id")
    inss_wh_value = _item(fields.Monetary, "inss_wh_value")
    insurance_value = _item(fields.Monetary, "insurance_value")
    ipi_base = _item(fields.Monetary, "ipi_base")
    ipi_base_type = _item(fields.Selection, "ipi_base_type")
    ipi_cst_code = _item(fields.Char, "ipi_cst_code", readonly=True, copy=False)
    ipi_cst_id = _item(fields.Many2one, "ipi_cst_id")
    ipi_devol_value = _item(fields.Monetary, "ipi_devol_value")
    ipi_guideline_id = _item(fields.Many2one, "ipi_guideline_id")
    ipi_percent = _item(fields.Float, "ipi_percent")
    ipi_reduction = _item(fields.Float, "ipi_reduction")
    ipi_tax_id = _item(fields.Many2one, "ipi_tax_id")
    ipi_value = _item(fields.Monetary, "ipi_value")
    irpj_base = _item(fields.Monetary, "irpj_base")
    irpj_percent = _item(fields.Float, "irpj_percent")
    irpj_reduction = _item(fields.Float, "irpj_reduction")
    irpj_tax_id = _item(fields.Many2one, "irpj_tax_id")
    irpj_value = _item(fields.Monetary, "irpj_value")
    irpj_wh_base = _item(fields.Monetary, "irpj_wh_base")
    irpj_wh_percent = _item(fields.Float, "irpj_wh_percent")
    irpj_wh_reduction = _item(fields.Float, "irpj_wh_reduction")
    irpj_wh_tax_id = _item(fields.Many2one, "irpj_wh_tax_id")
    irpj_wh_value = _item(fields.Monetary, "irpj_wh_value")
    issqn_base = _item(fields.Monetary, "issqn_base")
    issqn_deduction_amount = _item(fields.Monetary, "issqn_deduction_amount")
    issqn_desc_cond_amount = _item(fields.Monetary, "issqn_desc_cond_amount")
    issqn_desc_incond_amount = _item(fields.Monetary, "issqn_desc_incond_amount")
    issqn_eligibility = _item(fields.Selection, "issqn_eligibility")
    issqn_fg_city_id = _item(fields.Many2one, "issqn_fg_city_id")
    issqn_incentive = _item(fields.Selection, "issqn_incentive")
    issqn_other_amount = _item(fields.Monetary, "issqn_other_amount")
    issqn_percent = _item(fields.Float, "issqn_percent")
    issqn_reduction = _item(fields.Float, "issqn_reduction")
    issqn_tax_id = _item(fields.Many2one, "issqn_tax_id")
    issqn_value = _item(fields.Monetary, "issqn_value")
    issqn_wh_base = _item(fields.Monetary, "issqn_wh_base")
    issqn_wh_percent = _item(fields.Float, "issqn_wh_percent")
    issqn_wh_reduction = _item(fields.Float, "issqn_wh_reduction")
    issqn_wh_tax_id = _item(fields.Many2one, "issqn_wh_tax_id")
    issqn_wh_value = _item(fields.Monetary, "issqn_wh_value")
    manual_additional_data = _item(fields.Text, "manual_additional_data")
    national_taxation_code_id = _item(fields.Many2one, "national_taxation_code_id")
    nbm_id = _item(fields.Many2one, "nbm_id")
    nbs_id = _item(fields.Many2one, "nbs_id")
    ncm_id = _item(fields.Many2one, "ncm_id")
    operation_fiscal_type = _item(
        fields.Selection, "operation_fiscal_type", readonly=True, copy=False
    )
    operation_indicator_id = _item(fields.Many2one, "operation_indicator_id")
    other_value = _item(fields.Monetary, "other_value")
    p_devol = _item(fields.Float, "p_devol")
    partner_cfop_id = _item(fields.Many2one, "partner_cfop_id")
    partner_company_type = _item(
        fields.Selection, "partner_company_type", readonly=True, copy=False
    )
    partner_is_public_entity = _item(
        fields.Boolean, "partner_is_public_entity", readonly=True, copy=False
    )
    pis_base = _item(fields.Monetary, "pis_base")
    pis_base_id = _item(fields.Many2one, "pis_base_id")
    pis_base_type = _item(fields.Selection, "pis_base_type")
    pis_credit_id = _item(fields.Many2one, "pis_credit_id")
    pis_cst_code = _item(fields.Char, "pis_cst_code", readonly=True, copy=False)
    pis_cst_id = _item(fields.Many2one, "pis_cst_id")
    pis_percent = _item(fields.Float, "pis_percent")
    pis_reduction = _item(fields.Float, "pis_reduction")
    pis_tax_id = _item(fields.Many2one, "pis_tax_id")
    pis_value = _item(fields.Monetary, "pis_value")
    pis_wh_base = _item(fields.Monetary, "pis_wh_base")
    pis_wh_base_type = _item(fields.Selection, "pis_wh_base_type")
    pis_wh_percent = _item(fields.Float, "pis_wh_percent")
    pis_wh_reduction = _item(fields.Float, "pis_wh_reduction")
    pis_wh_tax_id = _item(fields.Many2one, "pis_wh_tax_id")
    pis_wh_value = _item(fields.Monetary, "pis_wh_value")
    pisst_base = _item(fields.Monetary, "pisst_base")
    pisst_base_type = _item(fields.Selection, "pisst_base_type")
    pisst_cst_code = _item(fields.Char, "pisst_cst_code", readonly=True, copy=False)
    pisst_cst_id = _item(fields.Many2one, "pisst_cst_id")
    pisst_percent = _item(fields.Float, "pisst_percent")
    pisst_reduction = _item(fields.Float, "pisst_reduction")
    pisst_tax_id = _item(fields.Many2one, "pisst_tax_id")
    pisst_value = _item(fields.Monetary, "pisst_value")
    price_gross = _item(fields.Monetary, "price_gross", readonly=True, copy=False)
    ref_document_item = _item(fields.Integer, "ref_document_item")
    ref_document_related_id = _item(fields.Many2one, "ref_document_related_id")
    service_type_id = _item(fields.Many2one, "service_type_id")
    tax_classification_id = _item(fields.Many2one, "tax_classification_id")
    tax_framework = _item(fields.Selection, "tax_framework", readonly=True, copy=False)
    tax_icms_or_issqn = _item(fields.Selection, "tax_icms_or_issqn")
    uom_id = _item(fields.Many2one, "uom_id")
    uot_id = _item(fields.Many2one, "uot_id")

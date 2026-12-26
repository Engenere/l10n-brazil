# Copyright 2026 Engenere.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
"""Public fiscal fields on invoices. Storage belongs to the fiscal document."""

from odoo import fields, models

from .fiscal_decorator_mixin import fiscal_related

_document = fiscal_related("fiscal_document_id")


# pylint: disable=consider-merging-classes-inherited
class AccountMoveFiscal(models.Model):
    _inherit = "account.move"

    amount_cbs_base = _document(
        fields.Monetary, "amount_cbs_base", readonly=True, copy=False
    )
    amount_cbs_value = _document(
        fields.Monetary, "amount_cbs_value", readonly=True, copy=False
    )
    amount_cofins_base = _document(
        fields.Monetary, "amount_cofins_base", readonly=True, copy=False
    )
    amount_cofins_value = _document(
        fields.Monetary, "amount_cofins_value", readonly=True, copy=False
    )
    amount_cofins_wh_base = _document(
        fields.Monetary, "amount_cofins_wh_base", readonly=True, copy=False
    )
    amount_cofins_wh_value = _document(
        fields.Monetary, "amount_cofins_wh_value", readonly=True, copy=False
    )
    amount_cofinsst_base = _document(
        fields.Monetary, "amount_cofinsst_base", readonly=True, copy=False
    )
    amount_cofinsst_value = _document(
        fields.Monetary, "amount_cofinsst_value", readonly=True, copy=False
    )
    amount_csll_base = _document(
        fields.Monetary, "amount_csll_base", readonly=True, copy=False
    )
    amount_csll_value = _document(
        fields.Monetary, "amount_csll_value", readonly=True, copy=False
    )
    amount_csll_wh_base = _document(
        fields.Monetary, "amount_csll_wh_base", readonly=True, copy=False
    )
    amount_csll_wh_value = _document(
        fields.Monetary, "amount_csll_wh_value", readonly=True, copy=False
    )
    amount_discount_value = _document(
        fields.Monetary, "amount_discount_value", readonly=True, copy=False
    )
    amount_estimate_tax = _document(
        fields.Monetary, "amount_estimate_tax", readonly=True, copy=False
    )
    amount_financial_discount_value = _document(
        fields.Monetary, "amount_financial_discount_value", readonly=True, copy=False
    )
    amount_financial_total = _document(
        fields.Monetary, "amount_financial_total", readonly=True, copy=False
    )
    amount_financial_total_gross = _document(
        fields.Monetary, "amount_financial_total_gross", readonly=True, copy=False
    )
    amount_freight_value = _document(
        fields.Monetary, "amount_freight_value", copy=False
    )
    amount_ibs_base = _document(
        fields.Monetary, "amount_ibs_base", readonly=True, copy=False
    )
    amount_ibs_value = _document(
        fields.Monetary, "amount_ibs_value", readonly=True, copy=False
    )
    amount_icms_base = _document(
        fields.Monetary, "amount_icms_base", readonly=True, copy=False
    )
    amount_icms_destination_value = _document(
        fields.Monetary, "amount_icms_destination_value", readonly=True, copy=False
    )
    amount_icms_origin_value = _document(
        fields.Monetary, "amount_icms_origin_value", readonly=True, copy=False
    )
    amount_icms_value = _document(
        fields.Monetary, "amount_icms_value", readonly=True, copy=False
    )
    amount_icmsfcp_base = _document(
        fields.Monetary, "amount_icmsfcp_base", readonly=True, copy=False
    )
    amount_icmsfcp_value = _document(
        fields.Monetary, "amount_icmsfcp_value", readonly=True, copy=False
    )
    amount_icmsfcpst_value = _document(
        fields.Monetary, "amount_icmsfcpst_value", readonly=True, copy=False
    )
    amount_icmssn_credit_value = _document(
        fields.Monetary, "amount_icmssn_credit_value", readonly=True, copy=False
    )
    amount_icmsst_base = _document(
        fields.Monetary, "amount_icmsst_base", readonly=True, copy=False
    )
    amount_icmsst_value = _document(
        fields.Monetary, "amount_icmsst_value", readonly=True, copy=False
    )
    amount_ii_base = _document(
        fields.Monetary, "amount_ii_base", readonly=True, copy=False
    )
    amount_ii_customhouse_charges = _document(
        fields.Monetary, "amount_ii_customhouse_charges", readonly=True, copy=False
    )
    amount_ii_value = _document(
        fields.Monetary, "amount_ii_value", readonly=True, copy=False
    )
    amount_inss_base = _document(
        fields.Monetary, "amount_inss_base", readonly=True, copy=False
    )
    amount_inss_value = _document(
        fields.Monetary, "amount_inss_value", readonly=True, copy=False
    )
    amount_inss_wh_base = _document(
        fields.Monetary, "amount_inss_wh_base", readonly=True, copy=False
    )
    amount_inss_wh_value = _document(
        fields.Monetary, "amount_inss_wh_value", readonly=True, copy=False
    )
    amount_insurance_value = _document(
        fields.Monetary, "amount_insurance_value", copy=False
    )
    amount_ipi_base = _document(
        fields.Monetary, "amount_ipi_base", readonly=True, copy=False
    )
    amount_ipi_value = _document(
        fields.Monetary, "amount_ipi_value", readonly=True, copy=False
    )
    amount_irpj_base = _document(
        fields.Monetary, "amount_irpj_base", readonly=True, copy=False
    )
    amount_irpj_value = _document(
        fields.Monetary, "amount_irpj_value", readonly=True, copy=False
    )
    amount_irpj_wh_base = _document(
        fields.Monetary, "amount_irpj_wh_base", readonly=True, copy=False
    )
    amount_irpj_wh_value = _document(
        fields.Monetary, "amount_irpj_wh_value", readonly=True, copy=False
    )
    amount_issqn_base = _document(
        fields.Monetary, "amount_issqn_base", readonly=True, copy=False
    )
    amount_issqn_value = _document(
        fields.Monetary, "amount_issqn_value", readonly=True, copy=False
    )
    amount_issqn_wh_base = _document(
        fields.Monetary, "amount_issqn_wh_base", readonly=True, copy=False
    )
    amount_issqn_wh_value = _document(
        fields.Monetary, "amount_issqn_wh_value", readonly=True, copy=False
    )
    amount_other_value = _document(fields.Monetary, "amount_other_value", copy=False)
    amount_pis_base = _document(
        fields.Monetary, "amount_pis_base", readonly=True, copy=False
    )
    amount_pis_value = _document(
        fields.Monetary, "amount_pis_value", readonly=True, copy=False
    )
    amount_pis_wh_base = _document(
        fields.Monetary, "amount_pis_wh_base", readonly=True, copy=False
    )
    amount_pis_wh_value = _document(
        fields.Monetary, "amount_pis_wh_value", readonly=True, copy=False
    )
    amount_pisst_base = _document(
        fields.Monetary, "amount_pisst_base", readonly=True, copy=False
    )
    amount_pisst_value = _document(
        fields.Monetary, "amount_pisst_value", readonly=True, copy=False
    )
    amount_price_gross = _document(
        fields.Monetary, "amount_price_gross", readonly=True, copy=False
    )
    amount_tax_withholding = _document(
        fields.Monetary, "amount_tax_withholding", readonly=True, copy=False
    )
    comment_ids = _document(fields.Many2many, "comment_ids", readonly=True, copy=False)
    company_l10n_br_ie_code_st = _document(fields.Char, "company_l10n_br_ie_code_st")
    customer_additional_data = _document(fields.Text, "customer_additional_data")
    date_in_out = _document(fields.Datetime, "date_in_out", copy=False)
    delivery_costs = _document(
        fields.Selection, "delivery_costs", readonly=True, copy=False
    )
    document_date = _document(fields.Datetime, "document_date", copy=False)
    document_key = _document(fields.Char, "document_key", copy=False)
    document_number = _document(fields.Char, "document_number", copy=False, store=True)
    document_related_ids = _document(
        fields.One2many, "document_related_ids", copy=False
    )
    document_serie = _document(fields.Char, "document_serie", readonly=True, copy=False)
    document_serie_id = _document(
        fields.Many2one, "document_serie_id", readonly=True, copy=False
    )
    document_type = _document(fields.Char, "document_type", readonly=True, copy=False)
    document_type_id = _document(fields.Many2one, "document_type_id", store=True)
    edoc_purpose = _document(
        fields.Selection, "edoc_purpose", readonly=True, copy=False
    )
    edoc_refund_credit_type = _document(fields.Selection, "edoc_refund_credit_type")
    edoc_refund_debit_type = _document(fields.Selection, "edoc_refund_debit_type")
    fiscal_additional_data = _document(fields.Text, "fiscal_additional_data")
    fiscal_amount_tax = _document(
        fields.Monetary, "fiscal_amount_tax", readonly=True, copy=False
    )
    fiscal_amount_total = _document(
        fields.Monetary, "fiscal_amount_total", readonly=True, copy=False
    )
    fiscal_amount_untaxed = _document(
        fields.Monetary, "fiscal_amount_untaxed", readonly=True, copy=False
    )
    fiscal_line_ids = _document(fields.One2many, "fiscal_line_ids", copy=False)
    fiscal_operation_id = _document(fields.Many2one, "fiscal_operation_id", store=True)
    fiscal_total_without_rtc = _document(
        fields.Monetary, "fiscal_total_without_rtc", readonly=True, copy=False
    )
    force_compute_delivery_costs_by_total = _document(
        fields.Boolean, "force_compute_delivery_costs_by_total"
    )
    imported_document = _document(fields.Boolean, "imported_document", copy=False)
    incoterm_id = _document(fields.Many2one, "incoterm_id", copy=False)
    ind_final = _document(fields.Selection, "ind_final")
    ind_pres = _document(fields.Selection, "ind_pres")
    issuer = _document(fields.Selection, "issuer")
    key_check_digit = _document(fields.Char, "key_check_digit")
    key_random_code = _document(fields.Char, "key_random_code")
    manual_customer_additional_data = _document(
        fields.Text, "manual_customer_additional_data"
    )
    manual_fiscal_additional_data = _document(
        fields.Text, "manual_fiscal_additional_data"
    )
    move_count = _document(fields.Integer, "move_count", readonly=True, copy=False)
    move_ids = _document(fields.One2many, "move_ids", copy=False)
    operation_name = _document(fields.Char, "operation_name", readonly=True, copy=False)
    partner_cnpj_cpf = _document(
        fields.Char, "partner_cnpj_cpf", readonly=True, copy=False
    )
    partner_l10n_br_ie_code = _document(
        fields.Char, "partner_l10n_br_ie_code", readonly=True, copy=False
    )
    partner_legal_name = _document(
        fields.Char, "partner_legal_name", readonly=True, copy=False
    )
    processador_edoc = _document(
        fields.Selection, "processador_edoc", readonly=True, copy=False
    )
    proxy_company_id = _document(fields.Many2one, "proxy_company_id")
    proxy_partner_id = _document(fields.Many2one, "proxy_partner_id")
    proxy_partner_shipping_id = _document(fields.Many2one, "proxy_partner_shipping_id")
    proxy_user_id = _document(fields.Many2one, "proxy_user_id")
    public_entity_type = _document(fields.Selection, "public_entity_type")
    rps_number = _document(fields.Char, "rps_number", copy=False)
    service_provider = _document(fields.Selection, "service_provider")
    state_edoc = _document(
        fields.Selection, "state_edoc", readonly=True, copy=False, store=True
    )
    state_fiscal = _document(fields.Selection, "state_fiscal", copy=False)
    total_weight = _document(fields.Float, "total_weight")
    transport_modal = _document(fields.Selection, "transport_modal")
    xml_error_message = _document(
        fields.Text, "xml_error_message", readonly=True, copy=False
    )

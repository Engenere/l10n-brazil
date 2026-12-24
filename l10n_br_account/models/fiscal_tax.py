# Copyright (C) 2009 - TODAY Renato Lima - Akretion
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import Command, api, fields, models


class FiscalTax(models.Model):
    _inherit = "l10n_br_fiscal.tax"

    def account_taxes(self, user_type="sale", fiscal_operation=False, company=False):
        if not self:
            return self.env["account.tax"]
        # `deductible_taxes` is company dependent, so reading it off the record
        # as it comes answers for whatever company sits in the environment, not
        # for the one the caller asked about. Every caller passes the company of
        # its own document, and the answer has to follow that company: otherwise
        # the same purchase line takes the deductible taxes or not depending on
        # which company the user happens to have selected.
        if fiscal_operation and company:
            fiscal_operation = fiscal_operation.with_company(company)
        # Caso a operação fiscal esteja definida para usar o impostos
        # dedutíveis os impostos contáveis dedutíveis são adicionados na linha
        # da movimentação/fatura
        with_deductible = bool(fiscal_operation and fiscal_operation.deductible_taxes)
        # Atualiza os impostos contábeis relacionados aos impostos fiscais
        return self._account_taxes(company).filtered(
            lambda tax: tax.type_tax_use == user_type
            and tax.active
            and (with_deductible or not tax.deductible)
        )

    def _account_taxes(self, company=False):
        """Account taxes of the account tax group of each fiscal tax, the first
        one when a fiscal tax group has several, searched once for all taxes."""
        account_tax_groups = self.env["account.tax.group"]
        for group in account_tax_groups.search(
            [("fiscal_tax_group_id", "in", self.tax_group_id.ids)]
        ):
            if group.fiscal_tax_group_id not in account_tax_groups.fiscal_tax_group_id:
                account_tax_groups |= group
        if not company:
            company = self.env.company
            if self.env.context.get("default_company_id") or self.env.context.get(
                "allowed_company_ids"
            ):
                company = self.env["res.company"].browse(
                    self.env.context.get("default_company_id")
                    or self.env.context.get("allowed_company_ids")[0]
                )
        return self.env["account.tax"].search(
            [
                ("tax_group_id", "in", account_tax_groups.ids),
                ("active", "=", True),
                ("company_id", "=", company.id),
            ]
        )

    def _create_account_tax(self):
        for fiscal_tax in self:
            account_taxes = fiscal_tax._account_taxes()
            if not account_taxes:
                tax_users = {"sale": "out", "purchase": "in"}

                for tax_use in tax_users.keys():
                    tax_values = {
                        "name": fiscal_tax.name + " " + tax_users.get(tax_use),
                        "type_tax_use": tax_use,
                        "fiscal_tax_ids": [Command.link(fiscal_tax.id)],
                        "tax_group_id": fiscal_tax.tax_group_id.account_tax_group().id,
                        "amount": 0.00,
                    }

                    self.env["account.tax"].create(tax_values)

            else:
                account_taxes.write({"fiscal_tax_ids": [Command.link(fiscal_tax.id)]})

    @api.model_create_multi
    def create(self, vals_list):
        fiscal_taxes = super().create(vals_list)
        fiscal_taxes._create_account_tax()
        return fiscal_taxes

    def unlink(self):
        for fiscal_tax in self:
            account_taxes = fiscal_tax._account_taxes()
            for account_tax in account_taxes:
                account_tax.fiscal_tax_ids -= fiscal_tax

                if not account_tax.fiscal_tax_ids:
                    active_datetime = fields.Datetime.to_string(fields.Datetime.now())

                    account_tax.write(
                        {
                            "name": (account_tax.name + " Inative " + active_datetime),
                            "fiscal_tax_ids": False,
                            "active": False,
                        }
                    )
        return super().unlink()

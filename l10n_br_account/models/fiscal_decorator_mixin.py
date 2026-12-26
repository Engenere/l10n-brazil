# Copyright (C) 2025 - TODAY Raphaël Valyi - Akretion
# Copyright 2026 Engenere.
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import api, models, tools
from odoo.osv import expression


def fiscal_related(link):
    """Return a function that declares, on an accounting model, a field of the
    fiscal record its ``link`` many2one points to."""

    def declare(field_type, name, readonly=False, copy=True, store=False):
        attrs = {
            "related": f"{link}.{name}",
            "readonly": readonly,
            "copy": copy,
            "required": False,
        }
        if store:
            # a column of the accounting model, to order and group by it
            attrs.update(store=True, precompute=True)
        else:
            attrs["related_sudo"] = False
        return field_type(**attrs)

    return declare


class FiscalDecoratorMixin(models.AbstractModel):
    _name = "l10n_br_account.decorator.mixin"
    _description = """Edit a fiscal document (line) through the accounting
    record that points to it: the fiscal fields of the accounting record are
    related fields over ``_fiscal_link``."""

    # many2one of the model to its fiscal record
    _fiscal_link = None
    # field of the record -> field of the fiscal record that keeps the same value
    _FISCAL_MIRRORS = {}

    @api.model
    def _is_fiscal_field(self, name):
        field = self._fields.get(name)
        return bool(field) and field.related == f"{self._fiscal_link}.{name}"

    @api.model
    @tools.ormcache()
    def _fiscal_field_names(self):
        return frozenset(name for name in self._fields if self._is_fiscal_field(name))

    @api.model
    @tools.ormcache()
    def _fiscal_stored_input_names(self):
        """Fiscal fields that are also a column of the record and can be
        written through it."""
        return frozenset(
            name
            for name in self._fiscal_field_names()
            if self._fields[name].store and not self._fields[name].readonly
        )

    def write(self, vals):
        stored = self._fiscal_stored_input_names().intersection(vals)
        if not stored or vals.get(self._fiscal_link):
            return super().write(vals)
        # the value has nowhere to go without a fiscal record: left in the
        # column of the record, it would say the record is a fiscal one
        without = self.filtered(lambda record: not record[self._fiscal_link])
        if not without:
            return super().write(vals)
        result = True
        if self - without:
            result = super(FiscalDecoratorMixin, self - without).write(vals)
        rest = {name: value for name, value in vals.items() if name not in stored}
        if rest:
            result = super(FiscalDecoratorMixin, without).write(rest)
        return result

    # -------------------------------------------------------------------------
    # SEARCH
    # -------------------------------------------------------------------------

    def _where_calc(self, domain, active_test=True):
        return super()._where_calc(self._fiscal_domain(domain), active_test)

    @api.model
    def _fiscal_domain(self, domain):
        """Make a record without fiscal record match what an empty fiscal field
        matches, as it did when the fiscal fields were inherited.

        Searching a related field only reaches the records that have a fiscal
        record: ``("fiscal_operation_id", "=", False)`` would leave out the
        lines of an invoice without fiscal document.
        """

        def is_fiscal_leaf(leaf):
            return (
                not isinstance(leaf, str)
                and isinstance(leaf[0], str)
                and self._is_fiscal_field(leaf[0])
            )

        if not any(is_fiscal_leaf(leaf) for leaf in domain):
            return domain
        result = []
        for leaf in expression.distribute_not(expression.normalize_domain(domain)):
            if is_fiscal_leaf(leaf) and self._fiscal_leaf_matches_empty(*leaf):
                result += ["|", (self._fiscal_link, "=", False)]
            result.append(leaf)
        return result

    @api.model
    def _fiscal_leaf_matches_empty(self, name, operator, value):
        if self._fields[name].type in ("one2many", "many2many"):
            return False
        if operator == "=":
            return value is False or value is None
        if operator in ("in", "not in") and not isinstance(value, bool):
            has_empty = any(item is False or item is None for item in value)
            return has_empty if operator == "in" else not has_empty
        return bool(value) and operator in expression.NEGATIVE_TERM_OPERATORS

    # -------------------------------------------------------------------------
    # VALUES GIVEN TO THE FISCAL RECORD
    # -------------------------------------------------------------------------

    @api.model
    def _pop_fiscal_vals(self, values):
        """Take the values of the fiscal record out of the ones of the record.

        That includes the fields only the fiscal record has: a module that
        extends the fiscal document gives it values through the invoice without
        having to declare its fields on the invoice.
        """
        fiscal_model = self.env[self._fields[self._fiscal_link].comodel_name]
        fiscal = {
            name: values.pop(name)
            for name in list(values)
            if self._is_fiscal_field(name)
            or (name not in self._fields and name in fiscal_model._fields)
        }
        for name, mirror in self._FISCAL_MIRRORS.items():
            if name in values:
                fiscal.setdefault(mirror, values[name])
        return fiscal

    @api.model
    def _fiscal_default_vals(self):
        """Defaults the context or the user gives to the fiscal fields of a new
        record. The fiscal record adds its own ones when it is created."""
        defaults = self.default_get(list(self._fiscal_field_names()))
        return {
            name: value
            for name, value in defaults.items()
            if self._is_fiscal_field(name)
        }

    @api.model
    def _add_missing_default_values(self, values):
        # those defaults go to the fiscal record when it is created (see
        # _fiscal_default_vals), not afterwards through the related fields
        defaults = super()._add_missing_default_values(values)
        fiscal_names = self._fiscal_field_names()
        for name in [name for name in defaults if name not in values]:
            if name in fiscal_names:
                del defaults[name]
        return defaults

    def _write_fiscal(self, name, value):
        """Give a value to the fiscal record."""
        fiscal = self[self._fiscal_link]
        if not fiscal:
            return
        if self.id:
            # saved record: most of the time the fiscal record already got the
            # value from the same create or write
            if fiscal[name] != value:
                fiscal[name] = value
        elif not fiscal.id:
            # unsaved fiscal record of the form: assigning the value, even the
            # same one, recomputes what depends on it
            fiscal[name] = value

    def _set_fiscal_input(self, name, value):
        """Assign a fiscal field of the record, reaching its fiscal record."""
        if not self.id:
            self[name] = value
        self._write_fiscal(name, value)

    def _fiscal_mirror_value(self, name):
        """Value of a field of the record as its fiscal record keeps it."""
        self.ensure_one()
        return self[name]

    def _mirror_to_fiscal(self, name):
        mirror = self._FISCAL_MIRRORS[name]
        for record in self:
            record._write_fiscal(mirror, record._fiscal_mirror_value(name))

    def _fiscal_mirror_is_frozen(self):
        """Whether the fiscal record keeps its own values, whatever the ORM
        computes on the record."""
        return False

    def _compute_field_value(self, field):
        """Carry to the fiscal record what the ORM computes on the record.

        Values the ORM computes by itself reach no inverse: without this the
        fiscal record keeps the former ones.
        """
        result = super()._compute_field_value(field)
        mirror = self._FISCAL_MIRRORS.get(field.name)
        if not mirror:
            return result
        for record in self:
            fiscal = record[self._fiscal_link]
            if not fiscal or record._fiscal_mirror_is_frozen():
                continue
            if fiscal.id and record._origin and not record.id:
                # saved record being edited in the form: the saved fiscal record
                # only changes when the form is saved
                continue
            value = record._fiscal_mirror_value(field.name)
            if fiscal[mirror] != value:
                fiscal[mirror] = value
        return result

    # -------------------------------------------------------------------------
    # FORM
    # -------------------------------------------------------------------------

    @api.model
    def _fiscal_onchange_applies(self, values, shown):
        """Whether the form edits a fiscal record."""
        return bool(shown)

    @api.model
    def _fiscal_onchange_new_vals(self, values):
        """Values a fiscal record not created yet takes from the form."""
        return {}

    @api.model
    def _fiscal_onchange_values(self, values):
        """Values of the form, completed for the records nested in it."""
        return values

    @api.model
    def _fiscal_nested_values(self, values):
        """Values of a record nested in the form of another one, with the
        unsaved copy of its fiscal record."""
        link = self._fiscal_link
        if isinstance(values.get(link), dict):
            return values
        fiscal_vals = {
            name: value for name, value in values.items() if self._is_fiscal_field(name)
        }
        for name, mirror in self._FISCAL_MIRRORS.items():
            if name in values:
                fiscal_vals.setdefault(mirror, values[name])
        if values.get(link):
            fiscal_vals["id"] = values[link]
        return dict(values, **{link: fiscal_vals})

    def onchange(self, values, field_name, field_onchange):
        """Edit the fiscal record as an unsaved copy.

        The form shows the fiscal record through related fields and the fiscal
        engine recomputes it while the user types. The record it works on is
        built here from the values of the form, as the ORM does for the parent
        of an ``_inherits``, so that nothing reaches the saved fiscal record
        before the form is saved, an imported one included.
        """
        link = self._fiscal_link
        shown = [name for name in field_onchange if self._is_fiscal_field(name)]
        if not link or not self._fiscal_onchange_applies(values, shown):
            return super().onchange(values, field_name, field_onchange)
        changed = [field_name] if isinstance(field_name, str) else field_name or []
        # what the fiscal record keeps of the record itself: its field -> value
        mirrored = {
            mirror: values[name]
            for name, mirror in self._FISCAL_MIRRORS.items()
            if name in values and name not in changed
        }
        fiscal_vals = {}
        if not changed:
            # first call: the ORM only adds the defaults (company, operation...)
            # once the record is built, too late for the fiscal record; and the
            # defaults of the fiscal record itself are no longer inherited
            missing = [name for name in shown if name not in values]
            defaults = self.default_get(missing)
            defaults.update(
                self.env[self._fields[link].comodel_name].default_get(
                    [name for name in missing if name not in defaults]
                )
            )
            values = dict(values, **defaults)
            fiscal_vals = {name: values[name] for name in shown if name in values}
            fiscal_vals = dict(mirrored, **fiscal_vals)
            to_apply = list(fiscal_vals)
        else:
            # the fiscal record starts with the other values of the form; the
            # changed ones are applied later, to recompute what depends on them
            to_apply = [name for name in changed if name in shown]
            if link not in changed:
                fiscal_vals = {
                    name: values[name]
                    for name in shown
                    if name in values and name not in changed
                }
                fiscal_vals = dict(mirrored, **fiscal_vals)
        given = {}
        if values.get(link):
            fiscal_vals["id"] = values[link]
        else:
            given = self._fiscal_onchange_new_vals(values)
            fiscal_vals.update(given)
        if changed:
            given = {}
        records = self.with_context(**{self._fiscal_apply_key(): (to_apply, given)})
        values = dict(self._fiscal_onchange_values(values), **{link: fiscal_vals})
        return super(FiscalDecoratorMixin, records).onchange(
            values, field_name, field_onchange
        )

    @api.model
    def _fiscal_apply_key(self):
        return f"fiscal_values_to_apply.{self._name}"

    def _onchange_eval(self, field_name, onchange, result):
        # Apply to the unsaved fiscal record the values given by the form (see
        # onchange), once, before the first onchange method runs. The ORM does
        # it at this point for inherited fields: sooner, marking the fields of
        # the record as modified would recompute the values given to it.
        to_apply, given = self.env.context.get(self._fiscal_apply_key(), ((), {}))
        if to_apply or given:
            fiscal = self[self._fiscal_link]
            if fiscal and not fiscal.id:
                for name in to_apply:
                    fiscal[name] = self[name]
                # last: on the first call the ORM resets what the new fiscal
                # record takes from its parent, which it does not have yet
                for name, value in given.items():
                    fiscal[name] = value
            to_apply.clear()
            given.clear()
        return super()._onchange_eval(field_name, onchange, result)

    def _has_onchange(self, field, other_fields):
        """A fiscal field also triggers an onchange when shown fiscal fields
        depend on it in the fiscal record, as it did when it was inherited."""
        if super()._has_onchange(field, other_fields):
            return True
        if not self._is_fiscal_field(field.name):
            return False
        return any(
            dependent in other_fields
            for dependent in self.pool.get_dependent_fields(field.related_field)
        )

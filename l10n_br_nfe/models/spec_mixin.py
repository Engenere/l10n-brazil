# Copyright 2026 Engenere - Felipe Motter Pereira
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import models


class NfeSpecMixin(models.AbstractModel):
    _inherit = "spec.mixin.nfe"

    # Importing an NF-e XML creates the records of the remaining NF-e models
    # (vehicle, volume, seal, card payment...), so the NFe user can read and
    # create them, never write or unlink (see _spec_auto_access_user_perms).
    _spec_user_access_perms = ("1", "0", "1", "0")

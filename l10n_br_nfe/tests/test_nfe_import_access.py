# Copyright 2026 Engenere - Felipe Motter Pereira
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

import base64
import os

from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged

from odoo.addons import l10n_br_nfe

XML_KEY = "35200181583054000129550010000009011062777168"
REFERENCED_KEY = "35200159594315000157550010000000022062777169"


@tagged("post_install", "-at_install")
class TestNFeImportAccess(TransactionCase):
    """An NFe user (no fiscal manager rights) imports a supplier NF-e XML
    whose transport, payment and referenced document groups create records
    of the remaining NF-e models."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        path = os.path.join(
            l10n_br_nfe.__path__[0],
            "tests",
            "nfe",
            "v4_00",
            "leiauteNFe",
            f"NFe{XML_KEY}.xml",
        )
        with open(path, "rb") as xml_file:
            cls.xml = xml_file.read()
        cls.company = cls.env.ref("base.main_company")
        # the issuer and the product already exist, so the import only
        # depends on the access to the NF-e sub-records
        cls.issuer = cls.env["res.partner"].search(
            [("cnpj_cpf_stripped", "=", "81583054000129")], limit=1
        )
        cls.product = cls.env["product.product"].search(
            [("default_code", "=", "E-COM11")], limit=1
        )
        cls.user = new_test_user(
            cls.env,
            login="nfe-import-user",
            groups="base.group_user,l10n_br_fiscal.group_user,"
            "l10n_br_nfe.group_user",
            company_id=cls.company.id,
            company_ids=[(6, 0, cls.company.ids)],
        )

    def _import_as_nfe_user(self):
        wizard = (
            self.env["l10n_br_fiscal.document.import.wizard"]
            .with_user(self.user)
            .create(
                {
                    "company_id": self.company.id,
                    "file": base64.b64encode(self.xml),
                }
            )
        )
        wizard._onchange_file()
        wizard._import_edoc()
        return wizard.document_id.sudo()

    def test_nfe_user_imports_supplier_xml(self):
        self.assertTrue(self.issuer)
        self.assertTrue(self.product)
        document = self._import_as_nfe_user()
        self.assertEqual(document.document_key, XML_KEY)
        self.assertEqual(document.partner_id, self.issuer)
        self.assertEqual(document.fiscal_line_ids.product_id, self.product)

    def test_nfe_user_import_creates_transport_records(self):
        Vehicle = self.env["nfe.40.tveiculo"]
        Volume = self.env["nfe.40.vol"]
        Seal = self.env["nfe.40.lacres"]
        vehicles_before = Vehicle.search([])
        volumes_before = Volume.search([])
        seals_before = Seal.search([])

        document = self._import_as_nfe_user()

        new_vehicle = Vehicle.search([]) - vehicles_before
        new_volume = Volume.search([]) - volumes_before
        new_seal = Seal.search([]) - seals_before
        self.assertEqual(len(new_vehicle), 1)
        self.assertEqual(document.nfe40_veicTransp, new_vehicle)
        self.assertEqual(new_vehicle.nfe40_placa, "TST1A23")
        self.assertEqual(len(new_volume), 1)
        self.assertEqual(document.nfe40_vol, new_volume)
        self.assertEqual(new_volume.nfe40_esp, "CAIXA")
        self.assertEqual(len(new_seal), 1)
        self.assertEqual(new_volume.nfe40_lacres, new_seal)
        self.assertEqual(new_seal.nfe40_nLacre, "TEST-SEAL-901")

    def test_nfe_user_import_creates_card_payment(self):
        Card = self.env["nfe.40.card"]
        cards_before = Card.search([])

        document = self._import_as_nfe_user()

        new_card = Card.search([]) - cards_before
        self.assertEqual(len(new_card), 1)
        self.assertEqual(document.nfe40_detPag.nfe40_card, new_card)
        self.assertEqual(new_card.nfe40_tpIntegra, "2")

    def test_nfe_user_import_creates_referenced_document(self):
        document = self._import_as_nfe_user()
        self.assertEqual(len(document.nfe40_NFref), 1)
        self.assertEqual(document.nfe40_NFref.nfe40_refNFe, REFERENCED_KEY)

    def test_nfe_user_cannot_write_or_unlink_sub_records(self):
        document = self._import_as_nfe_user()
        seal = document.nfe40_vol.nfe40_lacres.with_user(self.user)
        with self.assertRaises(AccessError):
            seal.write({"nfe40_nLacre": "CHANGED"})
        with self.assertRaises(AccessError):
            seal.unlink()

    def test_nfe_user_access_survives_module_update(self):
        access = self.env.ref("__import__.access_nfe_40_tveiculo_user")
        self.assertTrue(access.perm_create)
        self.assertFalse(access.perm_write)
        # the rule as it was before the NF-e access policy
        access.perm_create = False

        # what a module update does: the remaining NF-e models are reflected
        # again (in a post_install test _spec_reflection_needed is False, so
        # the reflection is called directly)
        loaded = self.env.registry._nfe_register_hook_loaded
        self.env["spec.mixin.nfe"]._reflect_remaining_schema_models(
            loaded["built"], loaded["remaining"], loaded["module"]
        )

        self.assertEqual(self.env.ref("__import__.access_nfe_40_tveiculo_user"), access)
        self.assertTrue(access.perm_read)
        self.assertTrue(access.perm_create)
        self.assertFalse(access.perm_write)
        self.assertFalse(access.perm_unlink)

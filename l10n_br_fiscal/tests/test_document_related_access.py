# Copyright 2026 Engenere - Felipe Motter Pereira
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged

FIRST_KEY = "35200159594315000157550010000000022062777169"
SECOND_KEY = "35200159594315000157550010000000032062777166"


@tagged("post_install", "-at_install")
class TestDocumentRelatedAccess(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.company = cls.env.ref("l10n_br_base.empresa_lucro_presumido")
        cls.other_company = cls.env.ref("l10n_br_base.empresa_simples_nacional")
        cls.document = cls.env.ref("l10n_br_fiscal.demo_nfe_same_state")
        cls.other_document = cls.env.ref("l10n_br_fiscal.demo_nfe_sn_same_state")
        cls.document_type = cls.env.ref("l10n_br_fiscal.document_55")
        cls.user = new_test_user(
            cls.env,
            login="fiscal-related-user",
            groups="base.group_user,l10n_br_fiscal.group_user",
            company_id=cls.company.id,
            company_ids=[(6, 0, cls.company.ids)],
        )
        cls.Related = cls.env["l10n_br_fiscal.document.related"]

    def _related_values(self, document):
        return {
            "document_id": document.id,
            "document_type_id": self.document_type.id,
            "document_key": FIRST_KEY,
        }

    def test_fiscal_user_creates_and_relates_own_company_documents(self):
        own_document = self.env.ref("l10n_br_fiscal.demo_nfe_other_state")
        related = self.Related.with_user(self.user).create(
            dict(
                self._related_values(self.document),
                document_related_id=own_document.id,
            )
        )
        related.write({"document_key": SECOND_KEY, "document_related_id": False})
        related.write({"document_related_id": own_document.id})
        self.assertEqual(related.document_id, self.document)
        self.assertEqual(related.document_key, SECOND_KEY)
        self.assertEqual(related.document_related_id, own_document)

        # a related document without owner, like the ones of the MDF-e
        unowned = self.Related.create(self._related_values(self.Related.document_id))
        # read from the database as the user, not from the cache of the creation
        unowned.invalidate_recordset()
        unowned_as_user = unowned.with_user(self.user)
        self.assertEqual(unowned_as_user.document_key, FIRST_KEY)
        unowned_as_user.write({"document_key": SECOND_KEY})
        self.assertEqual(unowned.document_key, SECOND_KEY)

    def test_fiscal_user_cannot_reach_other_company_documents(self):
        other_related = self.Related.create(self._related_values(self.other_document))
        with self.assertRaises(AccessError):
            other_related.with_user(self.user).write({"document_key": SECOND_KEY})
        self.assertEqual(other_related.document_key, FIRST_KEY)

        values = self._related_values(self.document)
        with self.assertRaises(AccessError):
            self.Related.with_user(self.user).create(
                dict(values, document_related_id=self.other_document.id)
            )
        related = self.Related.with_user(self.user).create(values)
        with self.assertRaises(AccessError):
            related.write({"document_related_id": self.other_document.id})
        self.assertFalse(related.sudo().document_related_id)

    def test_fiscal_user_cannot_move_a_reference_across_companies(self):
        # an own reference moved to a document of another company
        related = self.Related.with_user(self.user).create(
            self._related_values(self.document)
        )
        with self.assertRaises(AccessError):
            related.write({"document_id": self.other_document.id})
        self.assertEqual(related.sudo().document_id, self.document)

        # a reference without owner moved to a document of another company
        unowned = self.Related.create(self._related_values(self.Related.document_id))
        with self.assertRaises(AccessError):
            unowned.with_user(self.user).write({"document_id": self.other_document.id})
        self.assertFalse(unowned.document_id)

        # a reference without owner that already points to a document of
        # another company cannot be moved to a document of the user
        pointing = self.Related.create(
            dict(
                self._related_values(self.Related.document_id),
                document_related_id=self.other_document.id,
            )
        )
        with self.assertRaises(AccessError):
            pointing.with_user(self.user).write({"document_id": self.document.id})
        self.assertFalse(pointing.document_id)

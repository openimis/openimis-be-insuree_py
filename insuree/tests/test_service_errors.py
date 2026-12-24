from unittest import mock

from django.test import SimpleTestCase

from insuree.models import Family, Insuree
from insuree.services import FamilyService, InsureeService


class ServiceErrorTest(SimpleTestCase):
    """A failed write is returned as an error, not raised from the handler."""

    def setUp(self):
        self.insuree = Insuree(uuid="a-uuid", chf_id="123456789")

    def test_remove(self):
        with mock.patch.object(Insuree, "save_history", side_effect=RuntimeError):
            result = InsureeService(None).remove(self.insuree)
        self.assertEqual(result["title"], "123456789")
        self.assertEqual(result["list"][0]["detail"], "a-uuid")

    def test_cancel_policies(self):
        with mock.patch.object(Insuree, "insuree_policies", new_callable=mock.PropertyMock, side_effect=RuntimeError):
            result = InsureeService(None).cancel_policies(self.insuree)
        self.assertEqual(result["title"], "123456789")

    def test_delete_family(self):
        with mock.patch.object(Family, "members", new_callable=mock.PropertyMock, side_effect=RuntimeError):
            result = FamilyService(None).set_deleted(Family(uuid="f-uuid"), False)
        self.assertEqual(result["title"], "f-uuid")

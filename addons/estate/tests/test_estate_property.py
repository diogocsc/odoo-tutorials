from odoo.tests import Form, TransactionCase


class TestEstateProperty(TransactionCase):
    def test_total_area_updates_on_form(self):
        property_form = Form(self.env["estate.property"])
        property_form.living_area = 100
        self.assertEqual(property_form.total_area, 100)

        property_form.garden_area = 20
        self.assertEqual(property_form.total_area, 120)

        property_form.living_area = 75.5
        self.assertEqual(property_form.total_area, 95.5)

        property_form.garden_area = 0
        self.assertEqual(property_form.total_area, 75.5)

from datetime import timedelta

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase


class TestEstatePropertyOffer(TransactionCase):
    def test_new_offer_cannot_be_below_existing_lowest(self):
        partner = self.env["res.partner"].create({"name": "Offer partner"})
        property_record = self.env["estate.property"].create({
            "name": "Property",
            "expected_price": 100000,
        })
        offers = self.env["estate.property.offer"]
        values = {"partner_id": partner.id, "property_id": property_record.id}

        for price in (100000, 120000, 110000, 100000):
            offers.create({**values, "price": price})

        self.assertEqual(property_record.state, "offer_received")
        with self.assertRaises(UserError), self.env.cr.savepoint():
            offers.create({**values, "price": 99999})
        self.assertEqual(len(property_record.offer_ids), 4)

    def test_offer_deadline_on_property_form(self):
        partner = self.env["res.partner"].create({"name": "Offer partner"})
        today = fields.Date.context_today(self.env["estate.property.offer"])

        with Form(self.env["estate.property"]) as property_form:
            property_form.name = "Property"
            property_form.expected_price = 100000
            with property_form.offer_ids.new() as offer_form:
                offer_form.partner_id = partner
                offer_form.price = 90000
                self.assertEqual(offer_form.validity, 7)
                self.assertEqual(offer_form.date_deadline, today + timedelta(days=7))
                offer_form.validity = 10
                self.assertEqual(offer_form.date_deadline, today + timedelta(days=10))

        offer = property_form.record.offer_ids
        self.assertEqual(offer.validity, 10)
        self.assertEqual(offer.date_deadline, offer.create_date.date() + timedelta(days=10))

        with Form(offer) as offer_form:
            offer_form.date_deadline = offer.create_date.date() + timedelta(days=15)
        self.assertEqual(offer.validity, 15)

    def test_unsaved_offer_deadline_inverse(self):
        offer = self.env["estate.property.offer"].new({"validity": 7})
        today = fields.Date.context_today(offer)
        offer.date_deadline = today + timedelta(days=12)
        offer._compute_validity()
        self.assertEqual(offer.validity, 12)

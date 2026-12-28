from datetime import timedelta
from email import message

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare

class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"
    _rec_name = "name"

    name = fields.Char(string="Name", required=True)
    description = fields.Text(string="Description")
    user_id = fields.Many2one('res.users', string="User")

    postcode = fields.Char(string="Postcode")
    bedrooms = fields.Integer(string="Bedrooms", default = 2)
    bathrooms = fields.Integer(string="Bathrooms")
    garden = fields.Boolean(string="Garden")

    active = fields.Boolean(string="Active", default=True)
    date_availability = fields.Date(string="Date Availability", copy = False, default = lambda self: fields.Date.add(fields.Date.today(), months=3))
    expected_price = fields.Float(string="Expected Price", required=True)
    selling_price = fields.Float(string="Selling Price", readonly=True, copy = False)
    living_area = fields.Integer(string="Living Area")
    facades = fields.Integer(string="Facades")
    garden_area = fields.Integer(string="Garden Area")
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West')
    ])
    garage = fields.Boolean(string="Garage")

    state = fields.Selection([
        ('new', 'New'),
        ('offer_received', 'Offer Received'),
        ('offer_accepted', 'Offer Accepted'),
        ('sold', 'Sold'),
        ('canceled', 'Canceled')
    ], string="State", default='new')

    total_area = fields.Float(string="Total Area", compute="_compute_total_area")

    property_type_id = fields.Many2one('estate.property.type', string="Property Type")

    salesman_id = fields.Many2one('res.users', string="Salesman", default=lambda self: self.env.user)
    buyer_id = fields.Many2one('res.partner', string="Buyer")

    tag_ids = fields.Many2many('estate.property.tag', string="Tags")

    offer_ids = fields.One2many('estate.property.offer', 'property_id', string="Offers")

    best_price = fields.Float(string="Best Price", compute="_compute_best_price")

    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)',
        "Expected price must be greater than 0."
    )
    _check_selling_price = models.Constraint(
        'CHECK(selling_price >= 0)',
        "Selling price must be greater than or equal to 0."
    )


    def set_sold(self):
        for record in self:
            if record.state not in ['offer_accepted', 'new']:
                raise UserError("Only properties that are new or have an accepted offer can be marked as sold.")
            else:
                record.state = 'sold'
            return True

    def set_canceled(self):
        for record in self:
            if record.state == 'sold':
                raise UserError("Sold properties cannot be canceled.")
            record.state = 'canceled'
        return True


    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for record in self:
            record.total_area = (record.living_area or 0) + (record.garden_area or 0)

    @api.depends('offer_ids.price')
    def _compute_best_price(self):
        for record in self:
            record.best_price = max(record.offer_ids.mapped('price'), default=0)

    @api.constrains('selling_price', 'expected_price')  
    def _check_prices(self):
        for record in self:
            if record.selling_price and record.expected_price and float_compare(record.selling_price, record.expected_price*0.9, precision_digits=2) < 0:
                raise ValidationError("Selling price cannot be lower than 90% of the expected price.")

    @api.onchange("garden")
    def _onchange_garden(self):
        if not self.garden:
                self.garden_area = 0
                self.garden_orientation = False
        else:
                self.garden_area = 10
                self.garden_orientation = "north"

    @api.ondelete(at_uninstall=False)
    def _ondelete_property(self):
        for record in self:
            if record.state not in ['new', 'canceled']:
                raise UserError("Only properties that are new or canceled can be deleted.")

class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"
    _order = "sequence, name"
    name = fields.Char(string="Name", required=True)
    property_ids = fields.One2many('estate.property', 'property_type_id', string="Properties")
    sequence = fields.Integer(string="Sequence")

    _check_name = models.Constraint(
        'UNIQUE(name)',
        "Name must be unique."
    )

class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag"
    _order = "name"

    name = fields.Char(string="Name", required=True)
    color = fields.Integer(string="Color")

    _check_name = models.Constraint(
        'UNIQUE(name)',
        "Name must be unique."
    )

class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"

    price = fields.Float(string="Price", required=True)
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused')
    ], string="Status", copy=False)
    partner_id = fields.Many2one('res.partner', string="Partner", required=True)
    property_id = fields.Many2one('estate.property', string="Property", required=True, ondelete='cascade')

    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(string="Deadline", compute="_compute_date_deadline", inverse="_compute_validity")

    _check_price = models.Constraint(
        'CHECK(price > 0)',
        "Price must be greater than 0."
    )

    @api.model_create_multi
    def create(self, vals):
        record = super().create(vals)
        if record.property_id.state in ['offer_accepted', 'sold', 'canceled']:
            raise UserError("Cannot create an offer for a property that is already offer accepted, sold, or canceled.")
        elif min((record.property_id.offer_ids - record).mapped('price'), default=record.price) > record.price:            
            raise UserError("Cannot create an offer lower than the existing lowest offer.")
        else:
            record.property_id.state = 'offer_received'
        return record


    def action_accept(self):
        # Refuse all other offers for the same property
        for record in self:
            other_offers = self.search([('property_id', '=', record.property_id.id), ('id', '!=', record.id)])
            other_offers.write({'status': 'refused'})
        for record in self:
            record.status = 'accepted'
            record.property_id.buyer_id = record.partner_id
            record.property_id.selling_price = record.price
            record.property_id.state = 'offer_accepted'

    def action_refuse(self):
        for record in self:
            record.status = 'refused'

    def unlink(self):
        properties = self.filtered(
            lambda offer: offer.status == "accepted"
        ).mapped("property_id")
        result = super().unlink()
        properties.exists().write({"selling_price": 0.0})
        return result

    @api.depends('validity', 'create_date')
    def _compute_date_deadline(self):
        for record in self:
            start_date = record.create_date.date() if record.create_date else fields.Date.context_today(record)
            record.date_deadline = start_date + timedelta(days=record.validity)

    def _compute_validity(self):
        for record in self:
            if record.date_deadline:
                start_date = record.create_date.date() if record.create_date else fields.Date.context_today(record)
                record.validity = (record.date_deadline - start_date).days
            else:
                record.validity = 0

    
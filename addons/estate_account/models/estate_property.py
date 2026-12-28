
from odoo import models, fields, api
from odoo.fields import Command

import logging

logger = logging.getLogger(__name__)


class EstateProperty(models.Model):
    _inherit = "estate.property"

   # invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)
    COMMISSION_RATE = 0.6
    ADMINISTRATIVE_FEE = 100

    def set_sold(self):
     #  logger.info("[Estate Account] Setting property as sold")
        
        self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.buyer_id.id,
            'invoice_line_ids': [
                Command.create({
                'name': 'Commission for ' + self.name,
                'quantity': 1,
                'price_unit': self.selling_price*self.COMMISSION_RATE,
            }),
                Command.create({
                'name': 'Administrative Fee',
                'quantity': 1,
                'price_unit': self.ADMINISTRATIVE_FEE,
            }),
            ],
        })
    
        return super().set_sold()
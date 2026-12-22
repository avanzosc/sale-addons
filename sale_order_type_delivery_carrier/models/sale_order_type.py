# Copyright 2022 Alfredo de la Fuente - AvanzOSC
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
from odoo import fields, models


class SaleOrderType(models.Model):
    _inherit = "sale.order.type"

    carrier_id = fields.Many2one(
        string="Delivery method", comodel_name="delivery.carrier"
    )

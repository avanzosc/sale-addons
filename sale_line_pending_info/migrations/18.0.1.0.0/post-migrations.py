# Copyright 2026 Oihane Crucelaegui - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import logging

from openupgradelib import openupgrade

from odoo.addons.sale_line_pending_info import hooks

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    hooks.populate_sale_order_line_pending_delivery(env.cr)
    hooks.populate_sale_order_line_pending_invoicing(env.cr)
    hooks.populate_sale_order_line_shipped_pending_invoicing(env.cr)
    hooks.populate_sale_order_line_shipped_rate(env.cr)

    hooks.populate_sale_order_total_pending_delivery(env.cr)
    hooks.populate_sale_order_total_pending_invoicing(env.cr)
    hooks.populate_sale_order_total_shipped_pending_invoicing(env.cr)
    hooks.populate_sale_order_qty_ordered(env.cr)
    hooks.populate_sale_order_qty_delivered(env.cr)
    hooks.populate_sale_order_shipped_rate(env.cr)

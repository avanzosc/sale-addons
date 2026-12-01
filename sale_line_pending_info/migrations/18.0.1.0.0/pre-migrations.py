# Copyright 2026 Oihane Crucelaegui - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import logging

from openupgradelib import openupgrade

from odoo.addons.sale_line_pending_info import hooks

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    hooks.create_column_sale_order_line(env.cr)
    hooks.create_column_sale_order(env.cr)

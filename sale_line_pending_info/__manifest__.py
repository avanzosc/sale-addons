# Copyright 2020 Alfredo de la Fuente - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Sale Line Pending Info",
    "version": "18.0.1.1.0",
    "category": "Sales",
    "license": "AGPL-3",
    "author": "AvanzOSC",
    "website": "https://github.com/avanzosc/sale-addons",
    "depends": [
        "sale_order_line_input",
        "sale_order_line_menu",
        "sale_stock",
    ],
    "external_dependencies": {"python": ["openupgradelib"]},
    "data": [
        "views/sale_order_view.xml",
        "views/sale_order_line_view.xml",
    ],
    "installable": True,
    "pre_init_hook": "_pre_init_sale_pending_info",
    "post_init_hook": "_post_init_sale_pending_info",
}

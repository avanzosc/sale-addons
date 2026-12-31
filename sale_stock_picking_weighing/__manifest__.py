# Copyright 2026 AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Sale Stock Picking Weighing",
    "version": "18.0.1.0.1",
    "summary": "Manage gross, tare and net weights in sale orders.",
    "category": "Sales/Sales",
    "license": "AGPL-3",
    "author": "AvanzOSC",
    "website": "https://github.com/avanzosc/sale-addons",
    "depends": [
        "sale_stock",
        "l10n_es_deca_oca_origin",
        "stock_picking_weighing",
    ],
    "data": ["views/sale_order_views.xml"],
    "installable": True,
}

# Copyright 2021 Oihane Crucelaegui - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from datetime import date

from odoo import fields, models
from odoo.tools.safe_eval import safe_eval


class SaleProductAttributeReport(models.TransientModel):
    _name = "open.sale.product.attribute.list.report"
    _description = "Wizard to show Sale Line Product Attributes"

    year_select = fields.Selection(
        selection=[("previous", "Previous"), ("current", "Current"), ("next", "Next")],
        string="Year",
        required=True,
        default="current",
    )
    catalog_id = fields.Many2one(
        string="Catalogue",
        comodel_name="product.catalog.web",
    )
    internal_product_category_id = fields.Many2one(
        string="Internal Product Category",
        comodel_name="internal.product.category",
    )
    product_category_id = fields.Many2one(
        string="Product Category",
        comodel_name="product.category",
    )

    def _get_report_domain(self):
        self.ensure_one()
        year = (
            fields.Date.context_today(self).year
            + {
                "previous": -1,
                "current": 0,
                "next": 1,
            }[self.year_select]
        )
        domain = [
            ("date_order", ">=", fields.Datetime.to_string(date(year, 1, 1))),
            ("date_order", "<", fields.Datetime.to_string(date(year + 1, 1, 1))),
        ]
        if self.catalog_id:
            domain.append(("catalog_id", "=", self.catalog_id.id))
        if self.internal_product_category_id:
            domain.append(
                (
                    "internal_product_category_id",
                    "=",
                    self.internal_product_category_id.id,
                )
            )
        if self.product_category_id:
            domain.append(
                ("product_category_id", "child_of", self.product_category_id.id)
            )
        return domain

    def open_report(self):
        vals = self.env["ir.actions.actions"]._for_xml_id(
            "sale_report_product_attributes.action_product_attribute_sale_report"
        )
        context = safe_eval(vals.get("context") or "{}")
        # The wizard sets the period itself: the default "Last month" filter
        # would hide everything outside it.
        context.pop("search_default_last_month", None)
        vals["context"] = context
        vals["domain"] = self._get_report_domain()
        return vals

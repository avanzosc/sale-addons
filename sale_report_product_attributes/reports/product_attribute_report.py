from psycopg2.extensions import AsIs

from odoo import fields, models, tools


class ProductAttributeSaleReport(models.Model):
    _name = "product.attribute.sale.report"
    _description = "Product Attribute Sale Report"
    _auto = False
    _rec_name = "order_line_id"
    _order = "order_line_id,product_id,attribute_id"  # ,attribute_value_id"

    order_line_id = fields.Many2one("sale.order.line", "Order Line")
    order_id = fields.Many2one("sale.order", "Order")
    date_order = fields.Datetime(string="Date")
    catalog_id = fields.Many2one("product.catalog.web", "Catalogue")
    product_id = fields.Many2one(comodel_name="product.product", string="Product")
    product_tmpl_id = fields.Many2one("product.template", "Product Template")
    internal_product_category_id = fields.Many2one(
        "internal.product.category", "Internal Product Category"
    )
    product_category_id = fields.Many2one("product.category", "Product Category")
    attribute_id = fields.Many2one("product.attribute", "Product Attribute")
    attribute_value_id = fields.Many2one("product.attribute.value", "Attribute Value")
    product_uom_qty = fields.Float(
        "Ordered Qty",
        help="Quantity of the order line. Each order line appears once per "
        "attribute of its variant, so only add this up within one attribute.",
    )
    line_qty = fields.Float(
        "Line Quantity",
        help="Quantity of the order line, counted only once per line. Use it "
        "for totals that are not split by attribute.",
    )

    def _select(self):
        return """
            SELECT
                row_number() OVER () AS id,
                ol.id AS order_line_id,
                so.id AS order_id,
                so.date_order AS date_order,
                so.catalog_id AS catalog_id,
                p.id AS product_id,
                pt.id AS product_tmpl_id,
                pt.internal_category_id AS internal_product_category_id,
                pt.categ_id AS product_category_id,
                ptav.attribute_id AS attribute_id,
                ptav.product_attribute_value_id AS attribute_value_id,
                ol.product_uom_qty AS product_uom_qty,
                CASE
                    WHEN row_number() OVER (
                        PARTITION BY ol.id ORDER BY ptav.attribute_id, ptav.id
                    ) = 1
                    THEN ol.product_uom_qty
                    ELSE 0
                END AS line_qty
        """

    def _from(self):
        return """
            FROM sale_order_line ol
            JOIN sale_order so ON so.id = ol.order_id
            JOIN product_product p ON p.id = ol.product_id
            JOIN product_template pt ON pt.id = p.product_tmpl_id
            JOIN product_variant_combination pvc
                ON pvc.product_product_id = p.id
            JOIN product_template_attribute_value ptav
                ON ptav.id = pvc.product_template_attribute_value_id
        """

    def _where(self):
        return "WHERE so.state = 'sale'"

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            """CREATE or REPLACE VIEW %s AS (%s %s %s)""",
            (
                AsIs(self._table),
                AsIs(self._select()),
                AsIs(self._from()),
                AsIs(self._where()),
            ),
        )

from psycopg2.extensions import AsIs

from odoo import fields, models, tools


class ProductAttributeCatalogReport(models.Model):
    _name = "product.attribute.catalog.report"
    _description = "Product Attribute Catalog Report"
    _auto = False
    _rec_name = "catalog_id"
    _order = "catalog_id,product_id,attribute_id,attribute_value_id"

    catalog_id = fields.Many2one("product.catalog", "Catalogue")
    product_id = fields.Many2one(comodel_name="product.product", string="Product")
    attribute_id = fields.Many2one("product.attribute", "Product Attribute")
    attribute_value_id = fields.Many2one("product.attribute.value", "Attribute Value")

    def _catalog_template_query(self):
        """Templates of each catalog, following the same rules as
        ``product.catalog._get_product_templates``: the catalog pricelist
        items valid today, applied on a variant, a template, a category
        (and its children) or globally."""
        return """
            SELECT DISTINCT
                c.id AS catalog_id,
                pt.id AS product_tmpl_id
            FROM product_catalog c
            JOIN pricelist_item_catalog_rel rel ON rel.catalog_id = c.id
            JOIN product_pricelist_item pli ON pli.id = rel.pricelist_item_id
            LEFT JOIN product_product pli_variant ON pli_variant.id = pli.product_id
            LEFT JOIN product_category pli_categ ON pli_categ.id = pli.categ_id
            JOIN product_template pt ON pt.active
            JOIN product_category categ ON categ.id = pt.categ_id
            WHERE c.active
                AND (pli.date_start IS NULL OR pli.date_start::date <= CURRENT_DATE)
                AND (pli.date_end IS NULL OR pli.date_end::date >= CURRENT_DATE)
                AND (
                    (pli.applied_on = '0_product_variant'
                        AND pt.id = pli_variant.product_tmpl_id)
                    OR (pli.applied_on = '1_product'
                        AND pt.id = pli.product_tmpl_id)
                    OR (pli.applied_on = '2_product_category'
                        AND categ.parent_path LIKE pli_categ.parent_path || '%')
                    OR pli.applied_on = '3_global'
                )
        """

    def _query(self):
        return f"""
            SELECT
                row_number() OVER (
                    ORDER BY lines.catalog_id, lines.product_id,
                        lines.attribute_id, lines.attribute_value_id
                ) AS id,
                lines.*
            FROM (
                SELECT DISTINCT
                    ct.catalog_id AS catalog_id,
                    p.id AS product_id,
                    ptav.attribute_id AS attribute_id,
                    ptav.product_attribute_value_id AS attribute_value_id
                FROM ({self._catalog_template_query()}) ct
                JOIN product_product p
                    ON p.product_tmpl_id = ct.product_tmpl_id AND p.active
                JOIN product_variant_combination pvc
                    ON pvc.product_product_id = p.id
                JOIN product_template_attribute_value ptav
                    ON ptav.id = pvc.product_template_attribute_value_id
            ) lines
        """

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            "CREATE OR REPLACE VIEW %s AS (%s)",
            (AsIs(self._table), AsIs(self._query())),
        )

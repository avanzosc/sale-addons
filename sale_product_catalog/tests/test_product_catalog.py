# Copyright 2026 Lucía Echeverría - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestProductCatalog(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pricelist = cls.env["product.pricelist"].create(
            {"name": "Catalog pricelist"}
        )
        cls.catalog = cls.env["product.catalog"].create({"name": "Catalog"})
        cls.global_catalog = cls.env["product.catalog"].create(
            {"name": "Global catalog"}
        )
        cls.parent_category = cls.env["product.category"].create(
            {"name": "Parent category"}
        )
        cls.child_category = cls.env["product.category"].create(
            {"name": "Child category", "parent_id": cls.parent_category.id}
        )
        cls.other_category = cls.env["product.category"].create(
            {"name": "Other category"}
        )
        cls.variant_product = cls.env["product.product"].create(
            {"name": "Variant product"}
        )
        cls.template_product = cls.env["product.product"].create(
            {"name": "Template product"}
        )
        cls.parent_product = cls.env["product.product"].create(
            {"name": "Parent product", "categ_id": cls.parent_category.id}
        )
        cls.child_product = cls.env["product.product"].create(
            {"name": "Child product", "categ_id": cls.child_category.id}
        )
        cls.other_product = cls.env["product.product"].create(
            {"name": "Other product", "categ_id": cls.other_category.id}
        )
        cls.variant_item = cls._create_item(
            product_id=cls.variant_product.id, catalog=cls.catalog
        )
        cls.template_item = cls._create_item(
            product_tmpl_id=cls.template_product.product_tmpl_id.id,
            catalog=cls.catalog,
        )
        cls.category_item = cls._create_item(
            categ_id=cls.parent_category.id, catalog=cls.catalog
        )
        cls.global_item = cls._create_item(catalog=cls.global_catalog)

    @classmethod
    def _create_item(cls, catalog, **values):
        vals = {
            "pricelist_id": cls.pricelist.id,
            "catalog_ids": [(6, 0, catalog.ids)],
        }
        vals.update(values)
        return cls.env["product.pricelist.item"].create(vals)

    def test_catalog_products_of_each_applied_on(self):
        """The catalog gets the products of every kind of pricelist item."""
        templates = self.catalog.product_tmpl_ids
        self.assertIn(self.variant_product.product_tmpl_id, templates)
        self.assertIn(self.template_product.product_tmpl_id, templates)
        self.assertIn(self.parent_product.product_tmpl_id, templates)
        self.assertIn(self.child_product.product_tmpl_id, templates)
        self.assertNotIn(self.other_product.product_tmpl_id, templates)

    def test_catalog_products_of_global_item(self):
        """A global pricelist item adds all the products to the catalog."""
        templates = self.global_catalog.product_tmpl_ids
        self.assertEqual(templates, self.env["product.template"].search([]))
        self.assertIn(self.other_product.product_tmpl_id, templates)

    def test_product_catalogs_of_each_applied_on(self):
        """The products get the catalogs of the items applied to them."""
        self.assertIn(self.catalog, self.variant_product.catalog_ids)
        self.assertIn(self.catalog, self.template_product.catalog_ids)
        self.assertIn(self.catalog, self.parent_product.catalog_ids)
        self.assertIn(self.catalog, self.child_product.catalog_ids)
        self.assertNotIn(self.catalog, self.other_product.catalog_ids)
        self.assertIn(self.global_catalog, self.other_product.catalog_ids)

    def test_remove_catalog_from_item(self):
        """Removing the catalog from an item updates the products."""
        self.variant_item.catalog_ids = [(5, 0, 0)]
        self.assertNotIn(self.catalog, self.variant_product.catalog_ids)
        self.assertNotIn(
            self.variant_product.product_tmpl_id, self.catalog.product_tmpl_ids
        )

    def test_unlink_item(self):
        """Unlinking an item updates the products."""
        self.category_item.unlink()
        self.assertNotIn(self.catalog, self.parent_product.catalog_ids)
        self.assertNotIn(self.catalog, self.child_product.catalog_ids)
        self.assertNotIn(
            self.parent_product.product_tmpl_id, self.catalog.product_tmpl_ids
        )

    def test_change_product_category(self):
        """Moving a product to another category updates its catalogs."""
        self.child_product.categ_id = self.other_category
        self.assertNotIn(self.catalog, self.child_product.catalog_ids)
        self.assertIn(self.catalog, self.parent_product.catalog_ids)

    def test_change_category_parent(self):
        """Moving a category updates the catalogs of its products."""
        self.child_category.parent_id = self.other_category
        self.assertNotIn(self.catalog, self.child_product.catalog_ids)

    def test_catalog_computed_counts_and_pricelists(self):
        """The catalog counts and pricelists are computed from its items."""
        self.assertEqual(self.catalog.pricelist_item_count, 3)
        self.assertEqual(self.catalog.pricelist_ids, self.pricelist)

    def test_get_product_templates_filtered_by_pricelist(self):
        """Only the items of the given pricelist are taken into account."""
        other_pricelist = self.env["product.pricelist"].create(
            {"name": "Other pricelist"}
        )
        self.assertFalse(self.catalog._get_product_templates(other_pricelist))
        self.assertEqual(
            self.catalog._get_product_templates(self.pricelist),
            self.catalog.product_tmpl_ids,
        )

    def test_action_open_pricelist_items(self):
        """The action opens the pricelist items linked to the catalog."""
        action = self.catalog.action_open_pricelist_items()
        item_ids = self.catalog.pricelist_item_ids.ids
        self.assertTrue(
            any(
                domain[0] == "id"
                and domain[1] == "in"
                and set(domain[2]) == set(item_ids)
                for domain in action["domain"]
                if isinstance(domain, list | tuple) and len(domain) == 3
            )
        )
        self.assertEqual(action["context"]["search_default_ongoing_price"], 1)

    def test_action_open_product_templates(self):
        """The action opens the product templates of the catalog."""
        action = self.catalog.action_open_product_templates()
        template_ids = self.catalog.product_tmpl_ids.ids
        self.assertTrue(
            any(
                domain[0] == "id"
                and domain[1] == "in"
                and set(domain[2]) == set(template_ids)
                for domain in action["domain"]
                if isinstance(domain, list | tuple) and len(domain) == 3
            )
        )

    def test_sale_order_catalogs_from_order_lines(self):
        """The sale order gets the catalogs and prebook flag of its lines."""
        partner = self.env["res.partner"].create({"name": "Catalog customer"})
        order = self.env["sale.order"].create({"partner_id": partner.id})
        self.env["sale.order.line"].create(
            {
                "order_id": order.id,
                "product_id": self.variant_product.id,
                "product_uom_qty": 1.0,
                "catalog_id": self.catalog.id,
            }
        )
        self.assertEqual(order.catalog_ids, self.catalog)
        self.assertFalse(order.is_prebook)

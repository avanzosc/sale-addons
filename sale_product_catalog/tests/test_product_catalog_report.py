# Copyright 2026 Lucía Echeverría - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import os
import tempfile
from datetime import timedelta

from xlsxwriter import Workbook

from odoo import fields
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestProductCatalogReport(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pricelist = cls.env["product.pricelist"].create(
            {"name": "Report pricelist"}
        )
        cls.catalog = cls.env["product.catalog"].create({"name": "Report catalog"})
        cls.attribute = cls.env["product.attribute"].create({"name": "Report colour"})
        cls.attribute_value = cls.env["product.attribute.value"].create(
            {"name": "Red", "attribute_id": cls.attribute.id}
        )
        cls.template = cls.env["product.template"].create(
            {
                "name": "Report product",
                "attribute_line_ids": [
                    (
                        0,
                        0,
                        {
                            "attribute_id": cls.attribute.id,
                            "value_ids": [(6, 0, [cls.attribute_value.id])],
                        },
                    )
                ],
            }
        )
        cls.product = cls.template.product_variant_id
        cls.item = cls.env["product.pricelist.item"].create(
            {
                "pricelist_id": cls.pricelist.id,
                "product_id": cls.product.id,
                "catalog_ids": [(6, 0, cls.catalog.ids)],
                "fixed_price": 12.5,
                "date_start": fields.Datetime.now() - timedelta(days=1),
                "date_end": fields.Datetime.now() + timedelta(days=1),
            }
        )
        cls.partner = cls.env["res.partner"].create({"name": "Report partner"})
        cls.partner.property_product_pricelist = cls.pricelist

    def _generate_report(self):
        report = self.env["report.catalog.product_xlsx"]
        with tempfile.NamedTemporaryFile(suffix=".xlsx") as tmp:
            workbook = Workbook(tmp.name)
            report.generate_xlsx_report(
                workbook,
                {"partner_id": self.partner.id},
                self.catalog,
            )
            workbook.close()
            self.assertGreater(os.path.getsize(tmp.name), 0)
        return report

    def test_generate_xlsx_report(self):
        self._generate_report()

    def test_get_product_pricelist_item_with_commitment_date(self):
        report = self._generate_report()
        self.catalog.commitment_date = fields.Date.today()
        pricelist_item = report.get_product_pricelist_item(
            self.product, self.catalog, self.partner
        )
        self.assertEqual(pricelist_item, self.item)

    def test_get_product_pricelist_item_without_partner(self):
        report = self.env["report.catalog.product_xlsx"]
        self.assertFalse(report.get_product_pricelist_item(self.product, self.catalog))

    def test_get_product_pricelist_item_from_base_pricelist(self):
        base_pricelist = self.env["product.pricelist"].create(
            {"name": "Base pricelist"}
        )
        self.item.base_pricelist_id = base_pricelist
        report = self.env["report.catalog.product_xlsx"]
        pricelist_item = report.get_product_pricelist_item(
            self.product, self.catalog, self.partner
        )
        self.assertFalse(pricelist_item)

    def test_export_xls_wizard(self):
        report = self.env.ref("sale_product_catalog.catalog_product_record_xlsx")
        wizard = self.env["report.catalog.product_xlsx.export"].create(
            {
                "partner_id": self.partner.id,
                "catalog_id": self.catalog.id,
            }
        )
        action = wizard.export_xls()
        self.assertEqual(action["type"], "ir.actions.report")
        self.assertEqual(action["report_name"], report.report_name)

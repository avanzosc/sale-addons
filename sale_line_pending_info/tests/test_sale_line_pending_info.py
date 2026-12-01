# Copyright 2019 Alfredo de la Fuente - AvanzOSC
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSaleLinePendingInfo(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.sale_model = cls.env["sale.order"]
        cls.report_model = cls.env["sale.report"]
        cls.partner = cls.env["res.partner"].create(
            {"name": "Test Sale Line Pending Info Partner"}
        )
        cls.storable_product = cls.env["product.product"].create(
            {
                "name": "Test storable product",
                "type": "consu",
                "is_storable": True,
                "list_price": 100.0,
                "taxes_id": [Command.clear()],
            }
        )
        cls.service_product = cls.env["product.product"].create(
            {
                "name": "Test service product",
                "type": "service",
                "list_price": 50.0,
                "taxes_id": [Command.clear()],
            }
        )

    def _create_sale_order(self, product, quantity, price_unit, discount=0.0):
        return self.sale_model.create(
            {
                "partner_id": self.partner.id,
                "order_line": [
                    Command.create(
                        {
                            "product_id": product.id,
                            "product_uom_qty": quantity,
                            "price_unit": price_unit,
                            "discount": discount,
                        }
                    )
                ],
            }
        )

    def test_sale_line_pending_info(self):
        sale = self._create_sale_order(self.storable_product, 10.0, 100.0, 10.0)
        line = sale.order_line
        self.assertEqual(line.qty_delivered_method, "stock_move")

        self.assertEqual(line.qty_pending_delivery, 10.0)
        self.assertEqual(line.amount_pending_delivery, 900.0)
        self.assertEqual(line.qty_pending_invoicing, 10.0)
        self.assertEqual(line.amount_pending_invoicing, 900.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 0.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 0.0)
        self.assertEqual(line.shipped_rate, 0.0)
        self.assertEqual(line.team_id, sale.team_id)
        self.assertEqual(sale.qty_ordered, 10.0)
        self.assertEqual(sale.qty_delivered, 0.0)
        self.assertEqual(sale.shipped_rate, 0.0)

        sale.action_confirm()
        line.qty_delivered = 4.0

        self.assertEqual(line.qty_pending_delivery, 6.0)
        self.assertEqual(line.amount_pending_delivery, 540.0)
        self.assertEqual(line.qty_pending_invoicing, 10.0)
        self.assertEqual(line.amount_pending_invoicing, 900.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 4.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 360.0)
        self.assertEqual(line.shipped_rate, 40.0)
        self.assertEqual(sale.total_qty_pending_delivery, 6.0)
        self.assertEqual(sale.total_amount_pending_delivery, 540.0)
        self.assertEqual(sale.total_qty_pending_invoicing, 10.0)
        self.assertEqual(sale.total_amount_pending_invoicing, 900.0)
        self.assertEqual(sale.total_qty_shipped_pending_invoicing, 4.0)
        self.assertEqual(sale.total_amount_shipped_pending_invoicing, 360.0)
        self.assertEqual(sale.qty_delivered, 4.0)
        self.assertEqual(sale.shipped_rate, 40.0)

        invoice = sale._create_invoices()
        invoice.invoice_line_ids.quantity = 6.0
        self.assertEqual(line.qty_pending_invoicing, 4.0)
        self.assertEqual(line.amount_pending_invoicing, 360.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 0.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 0.0)

        invoice.invoice_line_ids.quantity = 2.0
        self.assertEqual(line.qty_pending_invoicing, 8.0)
        self.assertEqual(line.amount_pending_invoicing, 720.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 2.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 180.0)

        sale._action_cancel()
        self.assertEqual(sale.qty_ordered, 0.0)
        self.assertEqual(sale.qty_delivered, 0.0)
        self.assertEqual(sale.shipped_rate, 0.0)

    def test_sale_line_pending_info_overdelivered(self):
        sale = self._create_sale_order(self.storable_product, 10.0, 100.0)
        sale.action_confirm()
        line = sale.order_line
        line.qty_delivered = 12.0

        self.assertEqual(line.qty_pending_delivery, 0.0)
        self.assertEqual(line.amount_pending_delivery, 0.0)
        self.assertEqual(line.qty_pending_invoicing, 10.0)
        self.assertEqual(line.amount_pending_invoicing, 1000.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 12.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 1200.0)
        self.assertEqual(line.shipped_rate, 120.0)
        self.assertEqual(sale.qty_delivered, 12.0)
        self.assertEqual(sale.shipped_rate, 120.0)

    def test_sale_line_pending_info_manual_delivery(self):
        sale = self._create_sale_order(self.service_product, 5.0, 50.0)
        line = sale.order_line
        self.assertEqual(line.qty_delivered_method, "manual")

        self.assertEqual(line.qty_pending_delivery, 0.0)
        self.assertEqual(line.amount_pending_delivery, 0.0)
        self.assertEqual(line.qty_pending_invoicing, 5.0)
        self.assertEqual(line.amount_pending_invoicing, 250.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 0.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 0.0)
        self.assertEqual(line.shipped_rate, 0.0)

        sale.action_confirm()
        line.qty_delivered = 2.0

        self.assertEqual(line.qty_pending_delivery, 0.0)
        self.assertEqual(line.amount_pending_delivery, 0.0)
        self.assertEqual(line.qty_shipped_pending_invoicing, 2.0)
        self.assertEqual(line.amount_shipped_pending_invoicing, 100.0)
        self.assertEqual(line.shipped_rate, 40.0)

    def test_sale_line_pending_info_zero_quantity(self):
        sale = self._create_sale_order(self.service_product, 0.0, 50.0)
        line = sale.order_line
        sale.action_confirm()
        line.qty_delivered = 1.0
        self.assertEqual(line.shipped_rate, 0.0)
        self.assertEqual(sale.qty_ordered, 0.0)
        self.assertEqual(sale.qty_delivered, 1.0)
        self.assertEqual(sale.shipped_rate, 0.0)

    def test_sale_line_pending_info_report(self):
        query = self.report_model._query().lower()
        self.assertIn("as qty_pending_delivery", query)
        self.assertIn("as qty_pending_invoicing", query)
        self.assertIn("as amount_pending_delivery", query)
        self.assertIn("as amount_pending_invoicing", query)

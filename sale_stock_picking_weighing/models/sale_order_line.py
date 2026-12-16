# Copyright 2026 AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

WEIGHING_LINE_FIELDS = ["deca_weight", "tare", "weighing_discount"]


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # The DeCA weight is the gross weight: what the truck weighs.
    tare = fields.Float(copy=False)
    weighing_discount = fields.Float(
        string="Weight Discount",
        copy=False,
        help="Weight discounted from the quantity. It must be lower than the tare.",
    )
    picked = fields.Boolean(
        copy=False,
        help="The moves of the line are picked with its quantity.",
    )

    @api.constrains("tare", "weighing_discount")
    def _check_weighing_discount(self):
        for line in self:
            line._check_weighing_discount_value()

    def _check_weighing_discount_value(self):
        self.ensure_one()
        if self.weighing_discount < 0:
            raise ValidationError(_("The weight discount cannot be negative."))
        if self.weighing_discount and self.weighing_discount >= self.tare:
            raise ValidationError(
                _(
                    "The weight discount of %(product)s must be lower than the "
                    "tare: enter the tare first.",
                    product=self.product_id.display_name,
                )
            )

    def _check_weighing_tare(self):
        """The tare can be entered before the DeCA weight: it is only compared
        with the DeCA weight when there is one."""
        self.ensure_one()
        if self.deca_weight and self.tare > self.deca_weight:
            raise ValidationError(_("The tare weight cannot exceed the DeCA weight."))

    def _set_weighing_quantity(self):
        """Net weight: DeCA weight (gross weight) - tare - discount, if there is a
        DeCA weight."""
        self.ensure_one()
        if self.deca_weight:
            quantity = self.deca_weight - self.tare - self.weighing_discount
            if self.product_uom_qty != quantity:
                self.product_uom_qty = quantity

    @api.onchange("deca_weight", "tare", "weighing_discount")
    def _onchange_weighing(self):
        """Only the edited line is weighed: the others are not changed."""
        for line in self:
            line._check_weighing_tare()
            line._check_weighing_discount_value()
            line._set_weighing_quantity()

    @api.onchange("weighing_discount")
    def _onchange_weighing_discount_picked(self):
        for line in self:
            if line.weighing_discount > 0:
                line.picked = True

    def _sync_weighing_picked(self):
        """Picked lines: their open moves are picked with all their quantity. Lines
        that are not picked: their moves are not picked either."""
        for line in self:
            moves = line.move_ids.filtered(
                lambda move: move.state not in ("done", "cancel")
            )
            for move in moves:
                if line.picked:
                    if move.quantity != move.product_uom_qty:
                        move.quantity = move.product_uom_qty
                    move.picked = True
                elif move.picked:
                    move.picked = False

    def _get_weighing_move_vals(self):
        self.ensure_one()
        return {field: self[field] for field in WEIGHING_LINE_FIELDS}

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        # Also when the tare is not entered from the order form.
        lines.filtered("tare").order_id._update_weighing_dates()
        return lines

    def write(self, vals):
        orders = self.order_id
        result = super().write(vals)
        if set(WEIGHING_LINE_FIELDS) & vals.keys():
            # The weighing is managed in the order: it is copied to its moves.
            for line in self:
                line.move_ids.filtered(lambda move: move.state != "cancel").write(
                    line._get_weighing_move_vals()
                )
        if {"picked", "product_uom_qty"} & vals.keys():
            self.filtered(
                lambda line: "picked" in vals or line.picked
            )._sync_weighing_picked()
        if {"tare", "order_id", "display_type"} & vals.keys():
            (orders | self.order_id)._update_weighing_dates()
        return result

    def unlink(self):
        orders = self.order_id
        result = super().unlink()
        orders.exists()._update_weighing_dates()
        return result

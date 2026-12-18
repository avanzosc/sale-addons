# Copyright 2026 AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from zoneinfo import ZoneInfo

from odoo import api, fields, models

WEIGHING_STATE_COLORS = {
    "grey": "rgb(125,125,125)",
    "green": "rgb(0,225,0)",
    "yellow": "rgb(255,255,0)",
    "purple": "rgb(128,0,128)",
    "blue": "rgb(0,0,255)",
}

WEIGHING_ORDER_FIELDS = [
    "weighing_start_date",
    "weighing_end_date",
]


class SaleOrder(models.Model):
    _inherit = "sale.order"

    # Set when the first tare is entered.
    weighing_start_date = fields.Datetime(string="Start Date", copy=False)
    weighing_start_hour = fields.Float(
        string="Start Hour", compute="_compute_weighing_hours"
    )
    # Set when all the lines have a tare.
    weighing_end_date = fields.Datetime(string="End Date", copy=False)
    weighing_end_hour = fields.Float(
        string="End Hour", compute="_compute_weighing_hours"
    )

    weighing_state = fields.Selection(
        selection=[
            ("grey", "New"),
            ("green", "Weighing"),
            ("yellow", "Discounts"),
            ("purple", "Reviewed"),
            ("blue", "Done"),
        ],
        compute="_compute_weighing_state",
        store=True,
        help="Grey: no line has DeCA weight.\n"
        "Green: the truck is being weighed, a line has DeCA weight.\n"
        "Yellow: the truck is weighed, all the lines have DeCA weight and tare.\n"
        "Purple: all the lines are counted, they are all picked.\n"
        "Blue: the transfers of the order are done.",
    )
    weighing_color = fields.Char(string="Color", compute="_compute_weighing_color")

    def _has_weighing_state(self):
        """Whether the order shows a weighing state. Hook to restrict it; cancelled
        orders never show it."""
        self.ensure_one()
        return True

    @api.depends(
        "state",
        "order_line.display_type",
        "order_line.deca_weight",
        "order_line.tare",
        "order_line.picked",
        "picking_ids.state",
    )
    def _compute_weighing_state(self):
        for order in self:
            if order.state == "cancel" or not order._has_weighing_state():
                order.weighing_state = False
                continue
            lines = order._get_weighing_lines()
            weighed = all(line.deca_weight > 0 and line.tare > 0 for line in lines)
            pickings = order.picking_ids.filtered(
                lambda picking: picking.state != "cancel"
            )
            if pickings and all(picking.state == "done" for picking in pickings):
                order.weighing_state = "blue"
            elif lines and all(lines.mapped("picked")):
                order.weighing_state = "purple"
            elif lines and weighed:
                order.weighing_state = "yellow"
            elif any(line.deca_weight > 0 for line in lines):
                order.weighing_state = "green"
            else:
                order.weighing_state = "grey"

    @api.depends("weighing_state")
    def _compute_weighing_color(self):
        for order in self:
            order.weighing_color = WEIGHING_STATE_COLORS.get(order.weighing_state)

    @api.depends("weighing_start_date", "weighing_end_date")
    @api.depends_context("tz")
    def _compute_weighing_hours(self):
        for order in self:
            order.weighing_start_hour = order._get_local_hour(order.weighing_start_date)
            order.weighing_end_hour = order._get_local_hour(order.weighing_end_date)

    def _get_local_hour(self, date):
        """Return the hour of a datetime in the time zone of the user, as a float."""
        if not date:
            return 0.0
        tz = self.env.context.get("tz") or self.env.user.tz or "UTC"
        local = date.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo(tz))
        return local.hour + local.minute / 60 + local.second / 3600

    def _get_weighing_lines(self):
        self.ensure_one()
        return self.order_line.filtered(lambda line: not line.display_type)

    def _get_weighing_dates_vals(self):
        """Start date: when the first tare is entered. End date: when all the
        lines have a tare; it is emptied if a line without tare is added."""
        self.ensure_one()
        vals = {}
        lines = self._get_weighing_lines()
        lines_with_tare = lines.filtered(lambda line: line.tare > 0)
        now = fields.Datetime.now()
        if lines_with_tare and not self.weighing_start_date:
            vals["weighing_start_date"] = now
        if lines and lines_with_tare == lines:
            if not self.weighing_end_date:
                vals["weighing_end_date"] = now
        elif self.weighing_end_date:
            vals["weighing_end_date"] = False
        return vals

    @api.onchange("order_line")
    def _onchange_order_line_weighing_dates(self):
        self.update(self._get_weighing_dates_vals())

    def _update_weighing_dates(self):
        for order in self:
            vals = order._get_weighing_dates_vals()
            if vals:
                order.write(vals)

    def _get_weighing_picking_vals(self):
        self.ensure_one()
        return {field: self[field] for field in WEIGHING_ORDER_FIELDS}

    def action_weighing_pick_all(self):
        """Mark all the lines as picked."""
        for order in self:
            order._get_weighing_lines().filtered(
                lambda line: not line.picked
            ).picked = True
        return True

    def _action_confirm(self):
        result = super()._action_confirm()
        self.order_line.filtered("picked")._sync_weighing_picked()
        return result

    def write(self, vals):
        result = super().write(vals)
        if set(WEIGHING_ORDER_FIELDS) & vals.keys():
            # The weighing is managed in the order: it is copied to its transfers.
            for order in self:
                order.picking_ids.filtered(
                    lambda picking: picking.state != "cancel"
                ).write(order._get_weighing_picking_vals())
        return result

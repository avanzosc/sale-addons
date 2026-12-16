.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
    :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
    :alt: License: AGPL-3

============================
Sale Stock Picking Weighing
============================

Manages the weighing in the sale order, with the same behaviour as in the transfers
(module *stock_picking_weighing*), and copies it to the transfers of the order.

* The **DeCA Weight** of the order lines (module *l10n_es_deca_oca_origin*) is used as
  their gross weight: what the vehicle weighs. It is moved before the quantity, with
  the new columns **Tare** and **Weight Discount**. So the gross weight is the one
  shown in the DeCA document, the order and invoice reports, and the total DeCA
  weight of the order, the transfers and the invoices.
* Each line is weighed on its own, the others are not changed. When its DeCA weight,
  tare or weight discount change, the quantity (net weight) is its DeCA weight minus
  its tare minus its weight discount:

  * With only the DeCA weight, the quantity is the DeCA weight.
  * The tare can be entered before the DeCA weight: then the quantity is not changed
    until the DeCA weight is entered.
  * The tare cannot be greater than the DeCA weight.
* The weight discount cannot be negative and it must be lower than the tare.
* New column **Picked** in the order lines, after the quantity. It is marked when a
  weight discount is entered, and it can also be changed by hand.
* Weighing dates and hours in the sale order, in the delivery section of the **Other
  Info** tab:

  * **Start Date** is set with the current date and time when the first tare is
    entered, and **End Date** when all the lines have a tare. If a line without tare
    is added later, the end date is cleared.
  * The hours are computed in the time zone of the user and are shown after their date,
    on the same line.
* When the order is confirmed, the weighing dates are
  copied to its transfers, and the DeCA weight, tare and weight discount of each line
  are copied to its moves.
* Later changes of these values in the order are also copied to its transfers and
  moves that are not cancelled.
* The moves of picked lines that are not done nor cancelled are picked with all their
  quantity, when the order is confirmed and when the line is picked or its quantity
  changes. If the line is not picked anymore, its moves are not picked either. So the
  transfer can be validated when all the lines of the order are picked.

* The **Pick All** button marks all the lines of the orders with weighing state as
  picked.
* New field **Weighing State** in the sale order. Its color is shown before the name
  of the order in the form and as the first column of the list, and there are filters
  and a group by:

  * Grey (*New*): no line has DeCA weight.
  * Green (*Weighing*): a line has DeCA weight.
  * Yellow (*Discounts*): all the lines have DeCA weight and tare.
  * Purple (*Reviewed*): all the lines are picked.
  * Blue (*Done*): all the transfers of the order that are not cancelled are done.

  Cancelled orders have no weighing state. Other modules can restrict the orders that
  have it by overriding ``_has_weighing_state``.

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/avanzosc/sale-addons/issues>`_. In case of trouble,
please check there if your issue has already been reported. If you spotted
it first, help us smash it by providing detailed and welcomed feedback.

Do not contact contributors directly about support or help with technical issues.

Credits
=======

Contributors
------------

* Ana Juaristi <anajuaristi@avanzosc.es>
* Berezi Amubieta <bereziamubieta@avanzosc.es>

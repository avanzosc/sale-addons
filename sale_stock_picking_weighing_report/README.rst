.. image:: https://img.shields.io/badge/license-AGPL--3-blue.svg
   :target: https://opensource.org/licenses/AGPL-3.0
   :alt: License: AGPL-3

==================================
Sale Stock Picking Weighing Report
==================================

New report **Weighing Ticket** in the sale orders, with the layout of the weighbridge
ticket. It is the same ticket as the one printed from the transfers (module
*stock_picking_weighing_report*), with the data of the sale order and its lines
(module *sale_stock_picking_weighing*).

* Ticket number and date: number of the sale order and its order date.
* Licence plate of the tractor and, if any, of the trailer.
* In and out hours (HH:MM): start and end hours of the weighing of the order.
* Transport delivery note number and reference: number and customer reference of the
  sale order.
* Carrier: name and VAT of the carrier contact.
* Loader: name and address of the delivery address of the order.
* Origin and destination of the goods: the origin is the address of the warehouse of
  the order (or of the company) and the destination the delivery address.
* One line per order line, without sections and notes, with the material, the gross
  weight (DeCA weight), the tare, the weight discount and the net weight (quantity),
  and the total net weight under the net column. The material is the description of
  the line or, if the description is the name of the product with its internal
  reference, only the name of the product.
* DeCA notes of the order.

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/avanzosc/sale-addons/issues>`_. In case of trouble,
please check there if your issue has already been reported. If you spotted
it first, help us smash it by providing detailed and welcomed feedback.

Credits
=======

Contributors
------------

* Lucía Echeverría <luciaecheverria@avanzosc.es>
* Ana Juaristi <anajuaristi@avanzosc.es>

Do not contact contributors directly about support or help with technical issues.

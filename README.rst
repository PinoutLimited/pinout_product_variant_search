Pinout Product Variant Search
=============================

Odoo 17 addon that extends product variant lookup without replacing the standard
search order.

Behavior
--------

#. Odoo first searches product names, internal references, barcodes, and any
   standard or third-party search sources.
#. If the requested result limit is not filled, the addon tokenizes the query
   and searches product attribute value names and ``Variant Code`` values.
#. Standard results remain first and duplicate products are removed.

Examples:

* ``Bambu Smile`` matches a variant with attribute values
  ``PLA Basic Bambu Green`` and ``Smile``.
* ``BMGR SML`` matches the same variant when those values use the short codes
  ``BMGR`` and ``SML``.

The fallback is enabled globally for ``product.product`` Many2one fields. A
technical caller can disable it when needed:

.. code-block:: python

   products.with_context(pinout_product_variant_search_disabled=True)._name_search(
       "Bambu Smile"
   )

Configuration
-------------

Open the standard Product Attributes configuration and fill ``Variant Code`` for
the relevant attribute values. Codes are normalized to uppercase and must be
unique inside one attribute.

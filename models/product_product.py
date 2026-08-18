import re

from odoo import api, models
from odoo.osv import expression

POSITIVE_SEARCH_OPERATORS = frozenset({"=", "ilike", "=ilike", "like", "=like"})
SEARCH_DISABLED_CONTEXT_KEY = "pinout_product_variant_search_disabled"


class ProductProduct(models.Model):
    _inherit = "product.product"

    @api.model
    def _name_search(self, name, domain=None, operator="ilike", limit=None, order=None):
        domain = domain or []
        product_ids = list(
            super()._name_search(
                name,
                domain=domain,
                operator=operator,
                limit=limit,
                order=order,
            )
        )
        if not self._should_search_variant_attributes(
            name,
            operator,
            limit,
            product_ids,
        ):
            return product_ids

        extra_domain = self._product_variant_search_domain(name, operator)
        if product_ids:
            extra_domain = expression.AND(
                [extra_domain, [("id", "not in", product_ids)]]
            )
        extra_limit = limit - len(product_ids) if limit else None
        extra_product_ids = self._search(
            expression.AND([domain, extra_domain]),
            limit=extra_limit,
            order=order,
        )
        return product_ids + list(extra_product_ids)

    @api.model
    def _should_search_variant_attributes(
        self,
        name,
        operator,
        limit,
        product_ids,
    ):
        if not name or self.env.context.get(SEARCH_DISABLED_CONTEXT_KEY):
            return False
        if operator not in POSITIVE_SEARCH_OPERATORS:
            return False
        return not limit or len(product_ids) < limit

    @api.model
    def _product_variant_search_domain(self, name, operator):
        terms = re.findall(r"[\w-]+", name)
        if not terms:
            terms = [name]

        term_domains = []
        for term in terms:
            term_domains.append(
                expression.OR(
                    [
                        [("name", operator, term)],
                        [("default_code", operator, term)],
                        [
                            (
                                "product_template_attribute_value_ids."
                                "product_attribute_value_id.name",
                                operator,
                                term,
                            )
                        ],
                        [
                            (
                                "product_template_attribute_value_ids."
                                "product_attribute_value_id.variant_code",
                                operator,
                                term,
                            )
                        ],
                    ]
                )
            )
        return expression.AND(term_domains)

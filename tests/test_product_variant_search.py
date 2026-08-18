from odoo import Command
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestProductVariantSearch(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.plastic_attribute = cls.env["product.attribute"].create(
            {"name": "Search Plastic Type"}
        )
        cls.bambu_value = cls.env["product.attribute.value"].create(
            {
                "name": "PLA Basic Bambu Green",
                "attribute_id": cls.plastic_attribute.id,
                "variant_code": " bmgr ",
            }
        )
        cls.magenta_value = cls.env["product.attribute.value"].create(
            {
                "name": "PLA Basic Magenta",
                "attribute_id": cls.plastic_attribute.id,
                "variant_code": "MGNT",
            }
        )
        cls.emotion_attribute = cls.env["product.attribute"].create(
            {"name": "Search Urban Emotion"}
        )
        cls.smile_value = cls.env["product.attribute.value"].create(
            {
                "name": "Smile",
                "attribute_id": cls.emotion_attribute.id,
                "variant_code": "SML",
            }
        )
        cls.deadly_value = cls.env["product.attribute.value"].create(
            {
                "name": "Deadly",
                "attribute_id": cls.emotion_attribute.id,
                "variant_code": "DED",
            }
        )
        cls.template = cls.env["product.template"].create(
            {
                "name": "Variant Search Urban",
                "attribute_line_ids": [
                    Command.create(
                        {
                            "attribute_id": cls.plastic_attribute.id,
                            "value_ids": [
                                Command.set([cls.bambu_value.id, cls.magenta_value.id])
                            ],
                        }
                    ),
                    Command.create(
                        {
                            "attribute_id": cls.emotion_attribute.id,
                            "value_ids": [
                                Command.set([cls.smile_value.id, cls.deadly_value.id])
                            ],
                        }
                    ),
                ],
            }
        )
        cls.bambu_smile_variant = cls.template.product_variant_ids.filtered(
            lambda product: (
                set(
                    product.product_template_attribute_value_ids.product_attribute_value_id.ids
                )
                == {cls.bambu_value.id, cls.smile_value.id}
            )
        )
        cls.standard_product = cls.env["product.product"].create(
            {"name": "Bambu Smile Standard Product"}
        )

    def test_variant_code_is_normalized_and_unique_per_attribute(self):
        self.assertEqual(self.bambu_value.variant_code, "BMGR")

        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.env["product.attribute.value"].create(
                {
                    "name": "Duplicate Bambu Code",
                    "attribute_id": self.plastic_attribute.id,
                    "variant_code": "bmgr",
                }
            )

        other_attribute = self.env["product.attribute"].create(
            {"name": "Other Search Attribute"}
        )
        other_value = self.env["product.attribute.value"].create(
            {
                "name": "Same Code Other Attribute",
                "attribute_id": other_attribute.id,
                "variant_code": "bmgr",
            }
        )
        self.assertEqual(other_value.variant_code, "BMGR")

    def test_search_uses_attribute_names_and_codes_as_global_fallback(self):
        products = self.env["product.product"]

        name_result_ids = products._name_search("Bambu Smile", limit=20)
        self.assertEqual(name_result_ids[0], self.standard_product.id)
        self.assertIn(self.bambu_smile_variant.id, name_result_ids)

        code_result_ids = products._name_search("BMGR SML", limit=20)
        self.assertIn(self.bambu_smile_variant.id, code_result_ids)

    def test_standard_limit_is_respected_before_fallback(self):
        result_ids = self.env["product.product"]._name_search(
            "Bambu Smile",
            limit=1,
        )

        self.assertEqual(result_ids, [self.standard_product.id])

    def test_fallback_can_be_disabled_through_context(self):
        result_ids = (
            self.env["product.product"]
            .with_context(pinout_product_variant_search_disabled=True)
            ._name_search("Bambu Smile", limit=20)
        )

        self.assertIn(self.standard_product.id, result_ids)
        self.assertNotIn(self.bambu_smile_variant.id, result_ids)

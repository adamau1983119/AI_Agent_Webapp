"""Inline Who What Wear product-card chrome must be stripped (add-only rules)."""
import unittest

from app.utils.article_boilerplate import (
    apply_display_clean_to_topic,
    clean_extracted_text,
)


_SAMPLE = """
The Satin Tote Loulou de Saison Anthea day bag
Jump to review
$560 SHOP
The East-West Shoulder Bag Alaïa Le Teckel shoulder bag
Jump to review
$3,050 NET-A-PORTER
Save to wishlist
Dries Van Noten
embroidered clutch
$1,630 SSENSE
For example, at Celine Michael Rider knotted the handles of his flat, A4-ish-sized angular totes so that they were carried in the crooks of models’ arms rather than over their shoulders—a more elegant alternative to lugging them around as a typical “ work bag ”.
Photo: Courtesy of The Row, Celine, Mulberry, Louis Vuitton, Tory Burch
Flat Profile Totes It has become customary practice for The Row to reimagine humble staples as sought-after fashion items–hotel slides and rubbery pool flip-flops are among the label’s past hits–and this season, the canvas tote received a luxurious new look.
Save to wishlist
Loulou de Saison
Anthea day bag
$560 SHOP
Though these bags were shown alongside ready-to-wear that was very much suited to spring and summer purposes, the standout spring bag trends are fit to use all year round.
"""


class TestInlineCommerceChrome(unittest.TestCase):
    def test_strips_wishlist_review_price_shop_courtesy(self):
        body = clean_extracted_text(_SAMPLE)
        self.assertIn("Celine Michael Rider", body)
        self.assertIn("Flat Profile Totes", body)
        self.assertIn("standout spring bag trends", body)
        for noise in (
            "Jump to review",
            "Save to wishlist",
            "$560 SHOP",
            "$3,050 NET-A-PORTER",
            "$1,630 SSENSE",
            "Photo: Courtesy of The Row",
            "embroidered clutch",
            "Anthea day bag",
            "Loulou de Saison",
        ):
            self.assertNotIn(noise, body)

    def test_display_clean_hides_on_existing_topic(self):
        topic = {
            "sources": [{"content_clean": _SAMPLE, "original_content": _SAMPLE}],
            "translated_source_content": _SAMPLE,
            "source_content_i18n": {"en": _SAMPLE, "zh-TW": _SAMPLE},
        }
        apply_display_clean_to_topic(topic)
        for field in (
            topic["sources"][0]["content_clean"],
            topic["translated_source_content"],
            topic["source_content_i18n"]["en"],
        ):
            self.assertIn("Celine Michael Rider", field)
            self.assertNotIn("Save to wishlist", field)
            self.assertNotIn("Jump to review", field)
            self.assertNotIn("$560 SHOP", field)

    def test_keeps_end_appendix_cutoff_behavior(self):
        text = (
            "The trench coat is back this season, cut slightly oversized.\n"
            "選購時裝\n"
            "Los Angeles Apparel\n"
            "Baby Rib top\n"
        )
        body = clean_extracted_text(text)
        self.assertIn("trench coat", body)
        self.assertNotIn("選購時裝", body)
        self.assertNotIn("Los Angeles Apparel", body)


if __name__ == "__main__":
    unittest.main()

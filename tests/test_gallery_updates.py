import os
import unittest

import bing_gallery_github as gallery


class GalleryUpdateTests(unittest.TestCase):
    def test_deduplicates_only_identical_chinese_description(self):
        duplicate = "中国传统节日的介绍。"
        self.assertEqual(
            gallery.deduplicate_chinese_description(duplicate, duplicate),
            "",
        )
        self.assertEqual(
            gallery.deduplicate_chinese_description("额外说明。", duplicate),
            "额外说明。",
        )
        self.assertEqual(
            gallery.deduplicate_chinese_description("", duplicate),
            "",
        )

    def test_chinese_only_record_keeps_chinese_section_and_quick_fact(self):
        description = "中国传统节日的介绍。"
        quick_fact = "这项节日已有数百年历史。"
        images, _ = gallery.build_image_data(
            {
                "zh-CN": [
                    {
                        "startdate": "20261224",
                        "urlbase": "/th?id=OHR.Sample_EN-CN1234567890",
                        "title": "节日",
                    }
                ]
            },
            {
                "zh-CN": {
                    "Sample": {
                        "desc": description,
                        "quickFact": quick_fact,
                        "title": "节日",
                    }
                }
            },
        )

        self.assertEqual(len(images), 1)
        self.assertEqual(images[0]["desc"], "")
        self.assertEqual(images[0]["descZh"], description)
        self.assertEqual(images[0]["quickFactZh"], quick_fact)

    def test_en_ww_market_is_before_us_and_does_not_change_uk(self):
        self.assertEqual(
            [(market["code"], market["name"]) for market in gallery.MARKETS[:3]],
            [("en-ww", "GB"), ("en-US", "US"), ("en-GB", "UK")],
        )
        self.assertIn("en-ww", gallery.ENGLISH_MARKETS)

    def test_generated_template_uses_local_flag_asset(self):
        html = gallery.generate_html([])
        self.assertIn('src="assets/flags/en-ww.png"', html)
        self.assertNotIn("binghomepagewallpapers.x10host.com", html)
        self.assertTrue(os.path.isfile("assets/flags/en-ww.png"))
        self.assertIn("function marketIconHtml(m)", html)
        self.assertIn('class="international-flag" role="img"', html)
        self.assertIn("onerror=\"this.hidden=true;this.nextElementSibling.hidden=false\"", html)
        self.assertIn('class="flag-fallback"', html)

    def test_card_metadata_precedes_description_preview(self):
        html = gallery.generate_html([])
        card_renderer = html[html.index("function renderCardView()"):html.index("function renderDetailView(")]
        card_markup = card_renderer[card_renderer.index("h +="):]
        self.assertLess(
            card_markup.index("class=\"card-title\""),
            card_markup.index("class=\"card-date\""),
        )
        self.assertLess(
            card_markup.index("class=\"card-date\""),
            card_markup.index("class=\"card-copyright\""),
        )
        self.assertLess(card_markup.index("class=\"card-copyright\""), card_markup.index("+ dp +"))
        self.assertIn("(img.desc.length > 120 ? '&hellip;' : '')", card_renderer)

    def test_card_snippets_are_subtler_and_market_flags_do_not_wrap(self):
        html = gallery.generate_html([])
        self.assertRegex(html, r"\.card-desc\s*\{\s*font-size: 12px; color: #aaa;")
        self.assertIn(".card-date { font-size: 12px; color: #777;", html)
        self.assertIn("font-size: 11px; color: #888; line-height: 1.3; margin-top: 2px;", html)
        self.assertIn(".stream-desc {", html)
        self.assertIn("font-size: 13px; color: #bbb; line-height: 1.5;", html)
        self.assertIn("body.dark-mode .stream-desc { color: #bbb; }", html)
        self.assertIn("body.dark-mode .card-desc { color: #bbb; }", html)
        self.assertIn(".card-markets { display: flex; flex-wrap: nowrap;", html)

    def test_stream_and_card_previews_both_truncate_at_120_with_ellipsis(self):
        html = gallery.generate_html([])
        for renderer in ("renderStreamView()", "renderCardView()"):
            start = html.index("function " + renderer)
            end = html.find("\nfunction ", start + 1)
            renderer_html = html[start:end if end != -1 else None]
            self.assertIn("img.desc.substring(0, 120)", renderer_html)
            self.assertIn("(img.desc.length > 120 ? '&hellip;' : '')", renderer_html)
            self.assertNotIn("substring(0, 150)", renderer_html)

    def test_gallery_view_is_saved_and_restored_after_detail(self):
        html = gallery.generate_html([])
        self.assertIn("localStorage.getItem('bing-gallery-view')", html)
        self.assertIn("localStorage.setItem('bing-gallery-view', 'card')", html)
        self.assertIn("showView(wasDetail ? app.galleryView : app.currentView)", html)
        self.assertIn("app.currentView = app.galleryView;", html)


if __name__ == "__main__":
    unittest.main()

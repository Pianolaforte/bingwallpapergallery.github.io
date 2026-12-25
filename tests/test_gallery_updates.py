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

    def test_generated_template_preserves_flag_aspect_ratio_and_image_download(self):
        html = gallery.generate_html([])
        self.assertIn(
            "http://binghomepagewallpapers.x10host.com/images/flags/en-ww.png",
            html,
        )
        self.assertIn("function marketIconHtml(m)", html)
        self.assertIn(
            '<img class="international-flag" src="http://binghomepagewallpapers.x10host.com/images/flags/en-ww.png"',
            html,
        )
        self.assertIn("object-fit: contain", html)
        self.assertNotIn("background-size: cover", html)


if __name__ == "__main__":
    unittest.main()

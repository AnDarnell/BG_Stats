import unittest
from unittest.mock import Mock, patch

from wa2_integrations import _fetch_patch_notes


class FetchPatchNotesTests(unittest.TestCase):
    def setUp(self):
        _fetch_patch_notes.clear()

    def tearDown(self):
        _fetch_patch_notes.clear()

    @patch("wa2_integrations.requests.get")
    def test_includes_latest_patch_title_with_patch_prefix(self, mock_get):
        response = Mock()
        response.json.return_value = [
            {
                "title": "Patch 37.2 Is Now Live: Battlegrounds Season 15",
                "id": 24315645,
                "slug": "patch-372-is-now-live-battlegrounds-season-15",
            },
            {"title": "37.1 Patch Notes", "id": 123, "slug": "37-1-patch-notes"},
        ]
        mock_get.return_value = response

        result = _fetch_patch_notes(1)

        self.assertEqual(
            result,
            [
                {
                    "title": "Patch 37.2 Is Now Live: Battlegrounds Season 15",
                    "url": "https://hearthstone.blizzard.com/en-us/news/24315645/patch-372-is-now-live-battlegrounds-season-15",
                }
            ],
        )

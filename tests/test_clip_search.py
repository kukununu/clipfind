import os
import tempfile
import unittest
from unittest.mock import patch

from clip_search import SearchUnavailable, search, semantic_ready


def rows(*items):
    return [{"text": value} for value in items]


class SearchTests(unittest.TestCase):
    def test_exact_boundaries_and_case(self):
        self.assertEqual(
            search(
                rows("БЮДЖЕТ — утверждён.", "Перебюджетирование."),
                "БЮДЖЕТ утвержден",
                "exact",
            )[0]["index"],
            0,
        )
        self.assertEqual(
            search(rows("перераспределение"), "распределение", "exact"), []
        )

    def test_unicode(self):
        self.assertEqual(
            search(rows("СУММА: ＄５０００"), "5000", "exact")[0]["index"], 0
        )

    def test_kazakh_inflected_noun(self):
        self.assertEqual(
            search(
                rows("Мектепте жаңа кітаптар бар.", "Мектепшілік"),
                "мектеп",
                "forms",
                "kk",
            ),
            [{"index": 0, "score": 0.8}],
        )

    def test_kazakh_double_suffixes(self):
        self.assertEqual(
            search(rows("Кітаптарда жаңа тапсырмалар бар."), "кітап", "forms", "kk")[0][
                "index"
            ],
            0,
        )

    def test_russian_verbs_and_nouns(self):
        self.assertEqual(
            search(rows("Дети читают сказки."), "читать сказку", "forms", "ru")[0][
                "index"
            ],
            0,
        )

    def test_english_regular_and_irregular(self):
        self.assertEqual(
            search(
                rows("The children were running in a park."), "child run", "forms", "en"
            )[0]["index"],
            0,
        )

    def test_mixed_matching(self):
        rs = rows("Мектепте обсуждали размер бюджета.", "Про погоду говорили на радио.")
        self.assertEqual(search(rs, "мектеп бюджет", "forms", "mixed")[0]["index"], 0)

    def test_prefix_not_a_match(self):
        self.assertEqual(
            search(
                rows("programming programmingbook", "Мектепшілік", "каталог"),
                "мектеп",
                "forms",
                "kk",
            ),
            [],
        )
        self.assertEqual(search(rows("catalog cataloging"), "cat", "forms", "en"), [])

    def test_tokens_cannot_be_reused(self):
        self.assertEqual(
            search(rows("Мектепте жаңа сабақ бар."), "мектеп мектеп", "forms", "kk"), []
        )

    def test_missing_local_semantic_model(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict(os.environ, {"CLIPFIND_E5_DIR": folder}):
                self.assertFalse(semantic_ready())
                with self.assertRaises(SearchUnavailable):
                    search(rows("Один раз."), "Дважды", mode="semantic")

    def test_limit_and_index(self):
        rs = rows("Перебюджетирование.", "Бюджет:", "Объявили бюджет")
        self.assertEqual(
            [r["index"] for r in search(rs, "бюджет", "exact", limit=2)], [1, 2]
        )

    @unittest.skipUnless(semantic_ready(), "Verified local E5 weights not installed")
    def test_semantic_paraphrase_and_cross_language(self):
        rs = rows(
            "Из-за доставки стало дороже.",
            "В школе новая библиотека.",
            "Переходите на вокзал после обеда.",
            "На шахматном турнире было 20 человек.",
        )
        self.assertEqual(search(rs, "почему выросла цена", "forms"), [])
        self.assertEqual(search(rs, "почему выросла цена", "semantic")[0]["index"], 0)
        self.assertEqual(search(rs, "баға неге өсті", "semantic")[0]["index"], 0)
        self.assertEqual(
            search(rs, "How many people played in the chess competition?", "semantic")[
                0
            ]["index"],
            3,
        )

    @unittest.skipUnless(semantic_ready(), "Verified local E5 weights not installed")
    def test_transcript_edit_changes_semantic_results(self):
        rs = rows("У школы открылась новая библиотека.", "Доставка приехала ночью.")
        self.assertEqual(search(rs, "Жаңа кітапхана қайда?", "semantic")[0]["index"], 0)
        rs[0]["text"] = "Корабль вышел в море."
        rs[1]["text"] = "У школы открылась новая библиотека."
        self.assertEqual(search(rs, "Жаңа кітапхана қайда?", "semantic")[0]["index"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

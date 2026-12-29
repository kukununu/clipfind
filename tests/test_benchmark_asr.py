import unittest

from benchmarks.benchmark_asr import aggregate, distance, words


class TranscriptMetrics(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(distance(["бюджет"], ["бюджет"]), 0)

    def test_substitution(self):
        self.assertEqual(distance(["школы"], ["школа"]), 1)

    def test_insertion(self):
        self.assertEqual(distance(["новый", "план"], ["план"]), 1)

    def test_deletion(self):
        self.assertEqual(distance(["план"], ["новый", "план"]), 1)

    def test_empty_hypothesis(self):
        self.assertEqual(distance([], ["жоба", "туралы"]), 2)

    def test_hallucination_in_silence(self):
        self.assertEqual(distance(["спасибо"], []), 1)

    def test_kazakh_diacritics_distinguished(self):
        self.assertEqual(distance(list("казак"), list("қазақ")), 2)

    def test_punctuation_case(self):
        self.assertEqual(words("  «ҚАЗАҚ» — ТЕСТ! "), ["қазақ", "тест"])

    def test_yo_distinguished(self):
        self.assertNotEqual(words("все"), words("всё"))

    def test_mixed_homoglyphs_distinguished(self):
        self.assertNotEqual(words("С"), words("C"))

    def test_count_weighted_not_segment_weighted(self):
        rows = [
            {
                "words": 1,
                "word_errors": 1,
                "chars": 5,
                "char_errors": 1,
                "audio_seconds": 3,
                "wall_seconds": 1,
                "keyword_hit": False,
                "nonempty": True,
            },
            {
                "words": 9,
                "word_errors": 0,
                "chars": 35,
                "char_errors": 0,
                "audio_seconds": 7,
                "wall_seconds": 2,
                "keyword_hit": True,
                "nonempty": True,
            },
        ]
        out = aggregate(rows)
        self.assertEqual(out["wer"], 0.1)
        self.assertEqual(out["cer"], 0.025)
        self.assertEqual(out["rtf"], 0.3)
        self.assertEqual(out["keyword_hits"], 1)


if __name__ == "__main__":
    unittest.main()

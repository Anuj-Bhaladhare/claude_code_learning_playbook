import unittest

from text_utils import reading_time, slugify


class SlugifyTests(unittest.TestCase):
    def test_simple_title(self):
        self.assertEqual(slugify("hello world"), "hello-world")

    def test_punctuation_is_dropped(self):
        self.assertEqual(slugify("hello, world!"), "hello-world")

    def test_slug_is_lowercase(self):
        self.assertEqual(slugify("Hello World"), "hello-world")


class ReadingTimeTests(unittest.TestCase):
    def test_short_text_is_one_minute(self):
        self.assertEqual(reading_time("just a few words"), 1)

    def test_long_text(self):
        self.assertEqual(reading_time("word " * 600), 3)


if __name__ == "__main__":
    unittest.main()

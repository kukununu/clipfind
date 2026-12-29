from __future__ import annotations

import ast
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parent.parent


class LocalizedMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.language = None
        self.keys = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.language = attrs.get("lang")
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for name in ("data-i18n", "data-i18n-aria-label", "data-i18n-placeholder"):
            if name in attrs:
                self.keys.add(int(attrs[name]))


def catalog(script, name):
    prefix = f"const {name} = "
    return json.JSONDecoder().raw_decode(script.split(prefix, 1)[1])[0]


class LocalizationTest(TestCase):
    def test_every_static_translation_has_a_target(self):
        markup = LocalizedMarkup()
        markup.feed((ROOT / "web" / "index.html").read_text(encoding="utf-8"))
        script = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        pairs = catalog(script, "PAGE_TEXT")
        self.assertEqual(markup.language, "kk")
        self.assertEqual(markup.keys, set(range(len(pairs))))
        self.assertTrue({"interface-kk", "interface-ru", "language"} <= markup.ids)
        for index, pair in enumerate(pairs):
            with self.subTest(index=index):
                self.assertEqual(len(pair), 2)
                self.assertTrue(
                    all(isinstance(value, str) and value.strip() for value in pair)
                )

    def test_known_backend_messages_are_translated(self):
        script = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        translations = catalog(script, "TRANSLATIONS") | catalog(script, "SERVER_TEXT")
        visible = set()
        for path in [ROOT / "app.py", *(ROOT / "clipfind_server").glob("*.py")]:
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if (
                    isinstance(node, ast.Constant)
                    and isinstance(node.value, str)
                    and re.search("[А-Яа-яЁё]", node.value)
                ):
                    # Dynamic size/match notices are translated by pattern at runtime.
                    if isinstance(node.value, str) and node.value in {
                        "Файл слишком большой. Лимит видео: ",
                        "Файл слишком большой. Лимит: ",
                        " МиБ.",
                        "Совпадений в выбранных кадрах: ",
                    }:
                        continue
                    visible.add(node.value)
        self.assertGreater(len(visible), 50)
        for source in sorted(visible):
            with self.subTest(source=source):
                self.assertTrue(translations.get(source))

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import html2epub


class OutputPathTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.book = html2epub.Epub("Sample", epub_dir=self.directory / "work")
        self.book.add_chapter(html2epub.create_chapter_from_string(
            "<p>Example</p>", title="Chapter"
        ))

    def test_complete_path_preserves_filename(self):
        target = self.directory / "news_001.v2-zip.epub"
        result = self.book.create_epub(target)
        self.assertEqual(result, str(target))
        with ZipFile(target) as archive:
            self.assertIn(b"Example", archive.read("OEBPS/0.xhtml"))

    def test_named_output_keeps_existing_zip(self):
        companion = self.directory / "news_001.zip"
        companion.write_bytes(b"unrelated")
        result = self.book.create_epub(str(self.directory), epub_name="news_001.epub")
        self.assertEqual(result, str(self.directory / "news_001.epub"))
        self.assertEqual(companion.read_bytes(), b"unrelated")

    def test_existing_directory_with_epub_suffix(self):
        folder = self.directory / "books.epub"
        folder.mkdir()
        result = self.book.create_epub(folder)
        self.assertEqual(result, str(folder / "Sample.epub"))

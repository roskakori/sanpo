# Copyright (c) 2021, Thomas Aglassinger
# All rights reserved. Distributed under the BSD 3-Clause License.
import pytest

from sanpo.sanitize import sanitize_file, sanitized_lines
from tests._common import PoFileTest


def test_can_remove_pointless_lines():
    source_lines = [
        r'"Project-Id-Version: PACKAGE VERSION\n"',
        r'"Report-Msgid-Bugs-To: \n"',
        r'"POT-Creation-Date: 2021-01-01\\n"',
        r'"PO-Revision-Date: 2021-01-01\\n"',
        r'"Last-Translator: FULL NAME EMAIL@ADDRESS\n"',
        r'"Language-Team: LANGUAGE LL@li.org\n"',
        "PRESERVE",
    ]
    assert list(sanitized_lines(source_lines)) == ["PRESERVE"]


def test_can_preserve_metadata_lines():
    source_lines = [
        r'"Project-Id-Version: some 1.2.3\n"',
        r'"Report-Msgid-Bugs-To: bugs@example.com\n"',
        r'"Last-Translator: John Doe john@example.com\n"',
        r'"Language-Team: en en@example.com\n"',
    ]
    assert list(sanitized_lines(source_lines)) == source_lines


class TransformFileTest(PoFileTest):
    def test_can_remove_pointless_lines_in_file(self):
        self.write_po_file(self.test_can_remove_pointless_lines_in_file.__name__)
        initial_po_lines = self.po_lines()
        sanitize_file(self.po_path)
        transformed_po_lines = self.po_lines()
        assert initial_po_lines != transformed_po_lines

    def test_can_sanitize_str_path(self):
        self.write_po_file(self.test_can_sanitize_str_path.__name__)
        initial_po_lines = self.po_lines()
        sanitize_file(str(self.po_path))
        transformed_po_lines = self.po_lines()
        assert initial_po_lines != transformed_po_lines


def test_fails_on_int_po_file():
    with pytest.raises(TypeError, match="po_path must be a Path or str, but is <class 'int'>: 123"):
        sanitize_file(123)


def test_header_like_text_in_messages_is_preserved(tmp_path):
    path = tmp_path / "messages.po"
    header = '# Project translations\r\n#, fuzzy\r\nmsgid ""\r\nmsgstr ""\r\n"Language: de\\n"\r\n'
    date = '"PO-Revision-Date: 2025-01-01\\n"\r\n'
    entries = (
        "\r\n#. A field name in the documentation\r\n#: docs.py:5\r\n"
        'msgctxt "example"\r\nmsgid ""\r\n"POT-Creation-Date: example\\n"\r\n'
        'msgstr ""\r\n"PO-Revision-Date: Beispiel\\n"\r\n'
        '\r\nmsgid "example"\r\nmsgid_plural "examples"\r\n'
        'msgstr[0] "Beispiel"\r\nmsgstr[1] "Beispiele"\r\n'
    )
    path.write_bytes((header + date + entries).encode())
    sanitize_file(path)
    assert path.read_bytes() == (header + entries).encode()
    sanitize_file(path)
    assert path.read_bytes() == (header + entries).encode()


def test_file_without_header(tmp_path):
    path = tmp_path / "no-header.po"
    contents = 'msgid "example"\nmsgstr ""\n"PO-Revision-Date: sample\\n"\n'
    path.write_text(contents, encoding="utf-8")
    sanitize_file(path)
    assert path.read_text(encoding="utf-8") == contents


def test_header_without_messages(tmp_path):
    path = tmp_path / "header-only.po"
    header = 'msgid ""\nmsgstr ""\n"Language: en\\n"\n'
    path.write_text(header + '"POT-Creation-Date: 2025-01-01\\n"\n', encoding="utf-8")
    sanitize_file(path)
    assert path.read_text(encoding="utf-8") == header


def test_invalid_po_is_not_overwritten(tmp_path):
    path = tmp_path / "invalid.po"
    contents = 'msgid ""\nmsgstr ""\n"POT-Creation-Date: 2025-01-01\\n"\n\ninvalid directive\n'
    path.write_text(contents, encoding="utf-8")
    with pytest.raises(OSError, match="Syntax error"):
        sanitize_file(path)
    assert path.read_text(encoding="utf-8") == contents

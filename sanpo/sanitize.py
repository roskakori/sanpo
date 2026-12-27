# Copyright (c) 2021, Thomas Aglassinger
# All rights reserved. Distributed under the BSD 3-Clause License.
import logging
import re
from collections.abc import Iterable
from pathlib import Path

import polib

_LINE_PATTERNS_TO_REMOVE = [
    re.compile(line)
    for line in [
        r'"Project-Id-Version: PACKAGE VERSION\\n"',
        r'"Report-Msgid-Bugs-To: \\n"',
        r'"POT-Creation-Date: .+\\n"',
        r'"PO-Revision-Date: .+\\n"',
        r'"Last-Translator: FULL NAME EMAIL@ADDRESS\\n"',
        r'"Last-Translator: FULL NAME <EMAIL@ADDRESS>\\n"',
        r'"Language-Team: LANGUAGE LL@li.org\\n"',
        r'"Language-Team: LANGUAGE <LL@li.org>\\n"',
    ]
]

_log = logging.getLogger("sanpo")


def sanitize_file(po_path: Path | str):
    actual_po_path = path_from(po_path)
    _log.info("sanitizing %s", actual_po_path)
    with actual_po_path.open(encoding="utf-8", newline="") as po_file:
        lines = po_file.readlines()
    catalog = polib.pofile("".join(lines), encoding="utf-8")
    if not catalog.metadata:
        return

    # polib separates metadata from the message entries. Keep the original
    # spelling, wrapping and line endings instead of serializing the catalog.
    header_end = catalog[0].linenum - 1 if catalog else len(lines)
    header = lines[:header_end]
    cleaned = list(sanitized_lines(header))
    if cleaned != header:
        with actual_po_path.open("w", encoding="utf-8", newline="") as po_file:
            po_file.writelines(cleaned)
            po_file.writelines(lines[header_end:])


def path_from(po_path: Path | str) -> Path:
    if isinstance(po_path, Path):
        return po_path
    if isinstance(po_path, str):
        return Path(po_path)
    raise TypeError(f"po_path must be a Path or str, but is {type(po_path)}: {po_path!r}")


def sanitized_lines(source_lines: Iterable[str]) -> Iterable[str]:
    """Remove unhelpful metadata lines from a PO header."""
    for line in source_lines:
        line_has_to_be_removed = any(
            line_pattern_to_remove.match(line) for line_pattern_to_remove in _LINE_PATTERNS_TO_REMOVE
        )
        if not line_has_to_be_removed:
            yield line

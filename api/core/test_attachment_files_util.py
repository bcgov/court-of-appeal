import io

import pytest
from django.test import override_settings

from core.attachment_files_util import (
    _invalid_file_content,
    _invalid_file_extension,
)

PDF = b"%PDF-1.4\n" + b"0" * 300
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 300
EXE = b"MZ" + b"\x90" * 300


def _file(name, data):
    file = io.BytesIO(data)
    file.name = name
    return file


@override_settings(EFILING_ALLOWED_FILE_EXTENSIONS=("pdf", "png"))
@pytest.mark.parametrize(
    "name,invalid",
    [
        ("a.pdf", False),
        ("A.PDF", False),
        ("my.scan.png", False),
        ("a.exe", True),
        ("noextension", True),
        (".pdf", True),
    ],
)
def test_invalid_file_extension(name, invalid):
    assert _invalid_file_extension(_file(name, b"")) is invalid


@pytest.mark.parametrize(
    "name,data,invalid",
    [
        ("a.pdf", PDF, False),
        ("a.png", PNG, False),
        ("a.pdf", PNG, True),  # renamed file
        ("a.exe", EXE, True),  # not a PDF or image, even though content matches
        ("a.unknownext", PDF, True),
    ],
)
def test_invalid_file_content(name, data, invalid):
    file = _file(name, data)
    assert _invalid_file_content(file) is invalid
    assert file.tell() == 0

from pathlib import Path
from zipfile import ZipFile

from contextpill.exporters import export_package
from contextpill.models import ContextPill, Message


def test_export_package(tmp_path: Path):
    pill = ContextPill("Homepage amendments", "Client group", [Message("Client", "2026-12-10T10:14:00+06:00", "Change CTA")])
    package = export_package(pill, tmp_path)
    assert (package / "Homepage amendments.docx").is_file()
    assert (package / "Homepage amendments.md").is_file()
    assert (package / "Homepage amendments.json").is_file()
    assert (package / "manifest.json").is_file()
    with ZipFile(package / "Homepage amendments.docx") as archive:
        assert "word/document.xml" in archive.namelist()


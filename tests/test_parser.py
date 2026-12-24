from contextpill.parser import parse_chat_text
from contextpill.capture import _message_from_accessible_name


def test_parses_export_and_multiline():
    pill = parse_chat_text("10/12/2026, 10:14 - Rahim: Change the title\nAnd reduce spacing\n10/12/2026, 10:15 - Me: Okay")
    assert len(pill.messages) == 2
    assert pill.messages[0].sender == "Rahim"
    assert "reduce spacing" in pill.messages[0].text


def test_parses_compact_format():
    pill = parse_chat_text("[10:14 AM] Sarah: Replace the CTA")
    assert pill.messages[0].sender == "Sarah"
    assert pill.messages[0].text == "Replace the CTA"


def test_accessibility_message_preserves_attachment_type():
    message = _message_from_accessible_name("Rahim: Please review this Document 10:42 AM", 500)
    assert message is not None
    assert message.attachments[0].kind == "document"


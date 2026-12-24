from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
import tempfile
import time

from .models import Attachment, ContextPill, Message


TIME_RE = re.compile(r"(?<!\d)(\d{1,2}:\d{2}(?:\s?[APap][Mm])?)(?!\d)")
PROCESS_NAMES = ("WhatsApp.exe", "WhatsApp")
ATTACHMENT_LABELS = {
    "photo": "image", "image": "image", "sticker": "sticker",
    "video": "video", "gif": "gif", "audio": "audio",
    "voice message": "voice", "voice note": "voice",
    "document": "document", "pdf": "document", "contact": "contact",
    "location": "location", "poll": "poll", "link": "link",
}


class CaptureError(RuntimeError):
    pass


@dataclass(slots=True)
class RawElement:
    name: str
    control_type: str
    left: int
    top: int
    right: int
    bottom: int


def _message_from_accessible_name(name: str, window_midpoint: int) -> Message | None:
    clean = " ".join(name.split())
    if len(clean) < 2:
        return None
    time_matches = list(TIME_RE.finditer(clean))
    if not time_matches:
        return None
    time_match = time_matches[-1]
    timestamp = time_match.group(1)
    before = clean[:time_match.start()].strip(" ,–-")
    if not before:
        return None
    sender = "Unknown"
    text = before
    if ":" in before:
        possible_sender, possible_text = before.split(":", 1)
        if 0 < len(possible_sender) <= 80:
            sender, text = possible_sender.strip(), possible_text.strip()
    message = Message(sender, timestamp, text, source="uia", confidence=0.72)
    lower = clean.lower()
    for label, kind in ATTACHMENT_LABELS.items():
        if label in lower:
            message.attachments.append(Attachment("", kind=kind, caption=f"{kind.title()} attachment", acquisition="visible_metadata"))
            break
    return message


class WhatsAppAccessibilityCapture:
    """Read only the currently rendered WhatsApp UI through Windows UI Automation."""

    def find_window(self):
        try:
            from pywinauto import Desktop
            windows = Desktop(backend="uia").windows()
        except Exception as exc:
            raise CaptureError(f"Windows accessibility could not start: {exc}") from exc
        candidates = []
        for window in windows:
            try:
                title = window.window_text()
                process_name = window.element_info.process_id
                if "whatsapp" in title.lower():
                    candidates.append(window)
            except Exception:
                continue
        if not candidates:
            raise CaptureError("WhatsApp Desktop is not open or its window is not visible.")
        return max(candidates, key=lambda item: item.rectangle().width() * item.rectangle().height())

    def _visible_messages(self, window, capture_media: bool = False) -> list[tuple[int, object, Message]]:
        """Return top-position, UI element and normalized message for one viewport."""
        title = window.window_text().replace("WhatsApp", "").strip(" -") or "WhatsApp conversation"
        rect = window.rectangle()
        found: list[tuple[int, object, Message]] = []
        seen: set[str] = set()
        try:
            descendants = window.descendants()
        except Exception as exc:
            raise CaptureError(f"WhatsApp UI could not be inspected: {exc}") from exc
        for item in descendants:
            try:
                info = item.element_info
                name = (info.name or "").strip()
                item_rect = item.rectangle()
                if item_rect.width() < 20 or item_rect.height() < 10:
                    continue
                message = _message_from_accessible_name(name, rect.mid_point().x)
                if not message or message.identity in seen:
                    continue
                message.direction = "outgoing" if item_rect.mid_point().x > rect.mid_point().x else "incoming"
                if message.direction == "outgoing" and message.sender == "Unknown":
                    message.sender = "Me"
                if capture_media and message.attachments:
                    kind = message.attachments[0].kind
                    if kind in {"image", "sticker", "video", "gif", "document"}:
                        try:
                            from PIL import ImageGrab
                            media_dir = Path(tempfile.gettempdir()) / "ContextPill" / "captured-media"
                            media_dir.mkdir(parents=True, exist_ok=True)
                            media_path = media_dir / f"{message.identity}-{kind}.png"
                            ImageGrab.grab(bbox=(item_rect.left, item_rect.top, item_rect.right, item_rect.bottom), all_screens=True).save(media_path)
                            message.attachments[0].path = str(media_path)
                            message.attachments[0].acquisition = "window_capture"
                        except Exception:
                            pass
                seen.add(message.identity)
                found.append((item_rect.top, item, message))
            except Exception:
                continue
        found.sort(key=lambda pair: pair[0])
        return found

    def capture_visible(self) -> ContextPill:
        window = self.find_window()
        title = window.window_text().replace("WhatsApp", "").strip(" -") or "WhatsApp conversation"
        found = self._visible_messages(window, capture_media=True)
        if not found:
            raise CaptureError(
                "No complete message metadata was exposed by this WhatsApp version. "
                "Use Import/Paste, or copy messages into the review window."
            )
        return ContextPill(
            title="Client amendments",
            conversation=title,
            messages=[message for _, _, message in found],
            created_at=datetime.now().astimezone().isoformat(timespec="seconds"),
        )

    def capture_from_point_to_latest(self, x: int, y: int, max_pages: int = 250) -> ContextPill:
        """Capture the message under the original right-click and every later rendered message.

        WhatsApp virtualizes its timeline, so this walks the visible message pane page by page,
        deduplicates messages, and stops after repeated viewports at the bottom.
        """
        window = self.find_window()
        title = window.window_text().replace("WhatsApp", "").strip(" -") or "WhatsApp conversation"
        first = self._visible_messages(window, capture_media=True)
        if not first:
            raise CaptureError("No message was exposed at the selected WhatsApp position.")
        anchor_index = 0
        best_distance = float("inf")
        for index, (_, element, _) in enumerate(first):
            rect = element.rectangle()
            if rect.left <= x <= rect.right and rect.top <= y <= rect.bottom:
                anchor_index = index
                break
            distance = abs(rect.mid_point().y - y)
            if distance < best_distance:
                best_distance, anchor_index = distance, index
        ordered: list[Message] = []
        seen: set[str] = set()
        for _, _, message in first[anchor_index:]:
            if message.identity not in seen:
                seen.add(message.identity)
                ordered.append(message)
        unchanged = 0
        previous_signature = ""
        rect = window.rectangle()
        scroll_point = (int(rect.left + rect.width() * 0.72), int(rect.top + rect.height() * 0.70))
        try:
            window.set_focus()
        except Exception:
            pass
        from pywinauto import mouse
        for _ in range(max_pages):
            mouse.scroll(wheel_dist=-6, coords=scroll_point)
            time.sleep(0.32)
            page = self._visible_messages(window, capture_media=True)
            signature = "|".join(message.identity for _, _, message in page)
            new_count = 0
            for _, _, message in page:
                if message.identity not in seen:
                    seen.add(message.identity)
                    ordered.append(message)
                    new_count += 1
            if signature == previous_signature or new_count == 0:
                unchanged += 1
            else:
                unchanged = 0
            previous_signature = signature
            if unchanged >= 3:
                break
        return ContextPill(
            title="Client amendments",
            conversation=title,
            messages=ordered,
            created_at=datetime.now().astimezone().isoformat(timespec="seconds"),
        )


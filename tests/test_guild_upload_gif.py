import unittest
from types import SimpleNamespace

from bot.handlers.guild_manage import extract_upload_media


class GuildUploadGifTests(unittest.TestCase):
    def test_extract_upload_media_accepts_telegram_animation(self) -> None:
        message = SimpleNamespace(
            animation=SimpleNamespace(file_id="anim_123", file_name=None),
            document=None,
            video=None,
        )

        file_id, file_name = extract_upload_media(message)

        self.assertEqual(file_id, "anim_123")
        self.assertEqual(file_name, "animation.gif")

    def test_extract_upload_media_accepts_gif_document(self) -> None:
        message = SimpleNamespace(
            animation=None,
            document=SimpleNamespace(
                file_id="doc_456",
                file_name="party.gif",
                mime_type="image/gif",
            ),
            video=None,
        )

        file_id, file_name = extract_upload_media(message)

        self.assertEqual(file_id, "doc_456")
        self.assertEqual(file_name, "party.gif")

    def test_extract_upload_media_accepts_mp4_video(self) -> None:
        message = SimpleNamespace(
            animation=None,
            document=None,
            video=SimpleNamespace(
                file_id="video_789",
                file_name="loop.mp4",
                mime_type="video/mp4",
            ),
        )

        file_id, file_name = extract_upload_media(message)

        self.assertEqual(file_id, "video_789")
        self.assertEqual(file_name, "loop.mp4")

    def test_extract_upload_media_rejects_non_animation_files(self) -> None:
        message = SimpleNamespace(
            animation=None,
            document=SimpleNamespace(
                file_id="doc_999",
                file_name="notes.txt",
                mime_type="text/plain",
            ),
            video=None,
        )

        self.assertIsNone(extract_upload_media(message))


if __name__ == "__main__":
    unittest.main()

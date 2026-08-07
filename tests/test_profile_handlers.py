import pytest
from telegram.error import BadRequest

from app.bot.handlers import profile


class DummyQuery:
    def __init__(self, exc: Exception | None = None):
        self.exc = exc

    async def edit_message_text(self, text, parse_mode=None, reply_markup=None):
        if self.exc:
            raise self.exc


@pytest.mark.asyncio
async def test_safe_edit_message_ignores_not_modified_error():
    query = DummyQuery(BadRequest("Message is not modified: specified new message content and reply markup are exactly the same as a current content and reply markup of the message"))

    result = await profile._safe_edit_message(query, "same text")

    assert result is False

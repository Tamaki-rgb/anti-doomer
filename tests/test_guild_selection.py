import os
import unittest

os.environ.setdefault("BOT_TOKEN", "test-token")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.base import Base
from db.models.guild import Guild
from db.models.membership import Membership
from db.models.user import User
from bot.services import guild_service, user_service


class GuildSelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.session = self.SessionLocal()

    def tearDown(self) -> None:
        self.session.close()

    def test_get_guilds_for_user_returns_only_memberships(self) -> None:
        user = User(
            id=1,
            telegram_user_id=1001,
            hero_name="Hero",
            motivation="Motivation",
            main_goal="Goal",
        )
        guild_a = Guild(id=10, telegram_chat_id=111, title="Alpha")
        guild_b = Guild(id=20, telegram_chat_id=222, title="Beta")
        guild_c = Guild(id=30, telegram_chat_id=333, title="Gamma")
        self.session.add_all([user, guild_a, guild_b, guild_c])
        self.session.commit()
        self.session.refresh(user)

        self.session.add_all([
            Membership(id=100, user_id=user.id, guild_id=guild_a.id),
            Membership(id=200, user_id=user.id, guild_id=guild_b.id),
        ])
        self.session.commit()

        guilds = guild_service.get_guilds_for_user(self.session, user.id)

        self.assertEqual([guild.title for guild in guilds], ["Alpha", "Beta"])
        self.assertNotIn("Gamma", [guild.title for guild in guilds])

    def test_ensure_active_guild_restores_single_membership(self) -> None:
        user = User(
            id=2,
            telegram_user_id=1002,
            hero_name="Hero",
            motivation="Motivation",
            main_goal="Goal",
        )
        guild = Guild(id=40, telegram_chat_id=444, title="Solo Guild")
        self.session.add_all([user, guild])
        self.session.commit()
        self.session.add(Membership(id=300, user_id=user.id, guild_id=guild.id))
        self.session.commit()

        restored = user_service.ensure_active_guild(self.session, user)

        self.assertTrue(restored)
        self.assertEqual(user.active_guild_id, guild.id)

    def test_ensure_active_guild_uses_latest_membership_when_multiple_exist(self) -> None:
        user = User(
            id=3,
            telegram_user_id=1003,
            hero_name="Hero",
            motivation="Motivation",
            main_goal="Goal",
        )
        guild_a = Guild(id=50, telegram_chat_id=555, title="First")
        guild_b = Guild(id=60, telegram_chat_id=666, title="Second")
        self.session.add_all([user, guild_a, guild_b])
        self.session.commit()
        self.session.add_all([
            Membership(id=400, user_id=user.id, guild_id=guild_a.id),
            Membership(id=500, user_id=user.id, guild_id=guild_b.id),
        ])
        self.session.commit()

        restored = user_service.ensure_active_guild(self.session, user)

        self.assertTrue(restored)
        self.assertEqual(user.active_guild_id, guild_b.id)


if __name__ == "__main__":
    unittest.main()

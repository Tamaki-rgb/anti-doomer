from sqlalchemy.orm import Session
from db.models.title import TitleCatalog, UserTitle
from db.models.card import CardCatalog, UserCard


# ── Титулы ───────────────────────────────────────────────────

def get_title_catalog(db: Session) -> list[TitleCatalog]:
    return db.query(TitleCatalog).order_by(TitleCatalog.created_at.desc()).all()


def add_title_to_catalog(db: Session, code: str, name: str,
                          description: str | None = None) -> TitleCatalog:
    t = TitleCatalog(code=code, name=name, description=description)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


def grant_title(db: Session, user_id: int, title_code: str) -> UserTitle | None:
    existing = db.query(UserTitle).filter(
        UserTitle.user_id == user_id,
        UserTitle.title_code == title_code,
    ).first()
    if existing:
        return None
    ut = UserTitle(user_id=user_id, title_code=title_code)
    db.add(ut)
    db.commit()
    db.refresh(ut)
    return ut


def get_user_titles(db: Session, user_id: int) -> list[UserTitle]:
    return db.query(UserTitle).filter(UserTitle.user_id == user_id).all()


def get_active_title(db: Session, user_id: int) -> UserTitle | None:
    return db.query(UserTitle).filter(
        UserTitle.user_id == user_id,
        UserTitle.is_active == True,
    ).first()


def set_active_title(db: Session, user_id: int, title_code: str) -> bool:
    # Снимаем активность со всех титулов
    db.query(UserTitle).filter(UserTitle.user_id == user_id).update({"is_active": False})
    # Ставим нужный
    ut = db.query(UserTitle).filter(
        UserTitle.user_id == user_id,
        UserTitle.title_code == title_code,
    ).first()
    if not ut:
        db.commit()
        return False
    ut.is_active = True
    db.commit()
    return True


def get_title_info(db: Session, code: str) -> TitleCatalog | None:
    return db.query(TitleCatalog).filter(TitleCatalog.code == code).first()


# ── Карточки ─────────────────────────────────────────────────

def get_card_catalog(db: Session) -> list[CardCatalog]:
    return db.query(CardCatalog).order_by(CardCatalog.created_at.desc()).all()


def add_card_to_catalog(db: Session, code: str, name: str,
                         image_file_id: str,
                         description: str | None = None) -> CardCatalog:
    c = CardCatalog(code=code, name=name,
                    image_file_id=image_file_id, description=description)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


def grant_card(db: Session, user_id: int, card_code: str) -> UserCard | None:
    existing = db.query(UserCard).filter(
        UserCard.user_id == user_id,
        UserCard.card_code == card_code,
    ).first()
    if existing:
        return None
    uc = UserCard(user_id=user_id, card_code=card_code)
    db.add(uc)
    db.commit()
    db.refresh(uc)
    return uc


def get_user_cards(db: Session, user_id: int) -> list[UserCard]:
    return db.query(UserCard).filter(UserCard.user_id == user_id).all()


def get_active_card(db: Session, user_id: int) -> UserCard | None:
    return db.query(UserCard).filter(
        UserCard.user_id == user_id,
        UserCard.is_active == True,
    ).first()


def set_active_card(db: Session, user_id: int, card_code: str) -> bool:
    db.query(UserCard).filter(UserCard.user_id == user_id).update({"is_active": False})
    uc = db.query(UserCard).filter(
        UserCard.user_id == user_id,
        UserCard.card_code == card_code,
    ).first()
    if not uc:
        db.commit()
        return False
    uc.is_active = True
    db.commit()
    return True


def get_card_info(db: Session, code: str) -> CardCatalog | None:
    return db.query(CardCatalog).filter(CardCatalog.code == code).first()

"""Create the admin account and demo events: `python -m app.seed`."""

import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.config import Settings
from app.db.session import make_engine, make_session_factory
from app.domain.models import Event, EventCategory, Role, User
from app.domain.ports import PasswordHasher
from app.repositories.events import SqlEventRepository
from app.repositories.users import SqlUserRepository
from app.security.passwords import BcryptPasswordHasher
from app.services.auth_service import normalise_email

IST = timezone(timedelta(hours=5, minutes=30))


def _at(month: int, day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2027, month, day, hour, minute, tzinfo=IST)


# (code, name, venue, category, starts_at, price, seats)
DEMO_EVENTS = [
    (
        "CHN-CARNATIC-0115",
        "Season Encore: Carnatic Vocal Recital",
        "Narada Gana Sabha, Chennai",
        EventCategory.CONCERT,
        _at(1, 15, 18, 30),
        "400.00",
        300,
    ),
    (
        "MUM-INDIE-0118",
        "Indie Night at the Bandra Basement",
        "The Bandra Basement, Mumbai",
        EventCategory.CONCERT,
        _at(1, 18, 20),
        "799.00",
        120,
    ),
    (
        "DEL-STANDUP-0122",
        "Stand-up Night at the Hauz Khas Loft",
        "The Loft, Hauz Khas Village, Delhi",
        EventCategory.OTHER,
        _at(1, 22, 21),
        "499.00",
        80,
    ),
    (
        "AMD-RANJI-0125",
        "Ranji Trophy: Gujarat v Mumbai, Day 1",
        "Narendra Modi Stadium, Ahmedabad",
        EventCategory.SPORTS,
        _at(1, 25, 9, 30),
        "250.00",
        2000,
    ),
    (
        "KOL-BOOKFAIR-0130",
        "Kolkata Book Fair: Writers in Conversation",
        "Central Park Mela Ground, Salt Lake, Kolkata",
        EventCategory.CONFERENCE,
        _at(1, 30, 16),
        "0.00",
        250,
    ),
    (
        "MUM-SUPPER-0206",
        "Chef's Table: A Konkan Coast Supper",
        "Galley Kitchen, Colaba, Mumbai",
        EventCategory.OTHER,
        _at(2, 6, 20),
        "3500.00",
        3,
    ),
    (
        "MUM-PRITHVI-0207",
        "Ek Shaam, Do Kirdaar (Hindi play)",
        "Prithvi Theatre, Juhu, Mumbai",
        EventCategory.THEATRE,
        _at(2, 7, 19),
        "600.00",
        180,
    ),
    (
        "PUN-JAZZ-0207",
        "Jazz Evening at the Courtyard",
        "The Courtyard, Koregaon Park, Pune",
        EventCategory.CONCERT,
        _at(2, 7, 19, 30),
        "650.00",
        90,
    ),
    (
        "BLR-DEVCONF-0214",
        "Bengaluru Dev Conference",
        "NIMHANS Convention Centre, Bengaluru",
        EventCategory.CONFERENCE,
        _at(2, 14, 9, 30),
        "1500.00",
        400,
    ),
]


def seed(
    session: Session, hasher: PasswordHasher, *, admin_email: str, admin_password: str
) -> None:
    """Create the admin account and the demo events, skipping any that exist."""
    users = SqlUserRepository(session)
    email = normalise_email(admin_email)
    if users.get_by_email(email) is None:
        users.add(
            User(id=None, email=email, password_hash=hasher.hash(admin_password), role=Role.ADMIN)
        )

    events = SqlEventRepository(session)
    for code, name, venue, category, starts_at, price, seats in DEMO_EVENTS:
        if events.get_by_code(code) is None:
            events.add(
                Event(
                    id=None,
                    code=code,
                    name=name,
                    venue=venue,
                    category=category,
                    starts_at=starts_at,
                    ticket_price=Decimal(price),
                    seats_available=seats,
                )
            )


def main() -> None:
    settings = Settings()
    if not settings.admin_email or not settings.admin_password:
        sys.exit("Set ADMIN_EMAIL and ADMIN_PASSWORD (in the environment or .env) to seed.")
    session_factory = make_session_factory(make_engine(settings.database_url))
    with session_factory() as session:
        seed(
            session,
            BcryptPasswordHasher(settings.bcrypt_rounds),
            admin_email=settings.admin_email,
            admin_password=settings.admin_password,
        )
        session.commit()
    print(f"Seeded the admin account and {len(DEMO_EVENTS)} demo events.")


if __name__ == "__main__":
    main()

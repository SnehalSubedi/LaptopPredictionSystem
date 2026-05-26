"""Bootstrap (or promote) an admin user.

Usage:
    python scripts/bootstrap_admin.py --email you@example.com --password 'Secret123!' --name 'You'

If the user already exists, the password is left untouched and the user is just promoted to admin.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from laptop_price_predictor.core.postgres_config import SessionLocal, init_db
from laptop_price_predictor.core.security import hash_password
from laptop_price_predictor.models.db.user import User
from laptop_price_predictor.repositories.postgres.user_repository import user_repository


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or promote an admin user")
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--name", default=None)
    args = parser.parse_args()

    init_db()

    with SessionLocal() as db:
        existing = user_repository.get_by_email(db, args.email)
        if existing:
            existing.role = "admin"
            existing.is_active = True
            db.commit()
            print(f"Promoted existing user {existing.email} to admin (id={existing.id})")
            return 0

        user = User(
            email=args.email.lower(),
            password_hash=hash_password(args.password),
            full_name=args.name,
            role="admin",
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"Created admin user {user.email} (id={user.id})")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

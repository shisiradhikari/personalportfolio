"""Set a new admin password: python -m app.cli set-password you@example.com"""

import argparse
import asyncio
import getpass
import sys

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.mongo import create_client
from app.repositories.users import UserRepository


async def set_password(email: str, password: str) -> bool:
    settings = get_settings()
    async with create_client(settings.mongodb_uri) as client:
        users = UserRepository(client[settings.mongodb_database])
        return await users.set_password(email, hash_password(password))


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("set-password").add_argument("email")
    args = parser.parse_args()

    password = getpass.getpass("New password: ")
    if len(password) < 10:
        sys.exit("Use at least 10 characters.")
    if password != getpass.getpass("Repeat password: "):
        sys.exit("The passwords do not match.")
    if not asyncio.run(set_password(args.email, password)):
        sys.exit("No admin with that email.")
    print("Password changed. All existing sessions are signed out.")


if __name__ == "__main__":
    main()

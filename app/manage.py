"""Local operator command; no public endpoint can assign administrator roles."""
import argparse
from app.services.auth_service import promote_admin

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["promote-admin"])
    parser.add_argument("email")
    args = parser.parse_args()
    user = promote_admin(args.email)
    print(f"User {user['id']} is now an administrator")

if __name__ == "__main__":
    main()

import os

from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Create or update NexStore demo users"

    def handle(self, *args, **options):
        demo_users = [
            (
                "EVAL_ADMIN_USERNAME",
                "EVAL_ADMIN_PASSWORD",
                "ADMIN",
            ),
            (
                "EVAL_AUDITOR_USERNAME",
                "EVAL_AUDITOR_PASSWORD",
                "AUDITOR",
            ),
            (
                "EVAL_TECHNICIAN_USERNAME",
                "EVAL_TECHNICIAN_PASSWORD",
                "TECHNICIAN",
            ),
        ]

        configured_users = []

        # Validate all environment variables before modifying users.
        for username_env, password_env, role in demo_users:
            username = os.environ.get(username_env, "").strip()
            password = os.environ.get(password_env, "")

            if not username:
                raise CommandError(
                    f"Missing required environment variable: {username_env}"
                )

            if not password:
                raise CommandError(
                    f"Missing required environment variable: {password_env}"
                )

            configured_users.append((username, password, role))

        usernames = [username for username, _, _ in configured_users]

        if len(usernames) != len(set(usernames)):
            raise CommandError(
                "Demo usernames must be different."
            )

        passwords = [password for _, password, _ in configured_users]

        if len(passwords) != len(set(passwords)):
            raise CommandError(
                "Demo passwords must be different."
            )

        for username, password, role in configured_users:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "role": role,
                    "is_active": True,
                },
            )

            user.role = role
            user.is_active = True
            user.set_password(password)
            user.save()

            action = "created" if created else "updated"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{username} {action} successfully."
                )
            )
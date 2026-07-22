import os
from datetime import date, time

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files import File
from django.core.management.base import BaseCommand

from events.models import Event


class Command(BaseCommand):
    help = "Creates sample events with posters"

    def handle(self, *args, **kwargs):

        # Get the admin user
        admin = User.objects.filter(is_superuser=True).first()

        if not admin:
            self.stdout.write(
                self.style.ERROR(
                    "No superuser found. Please create one using:\n"
                    "python manage.py createsuperuser"
                )
            )
            return

        # Sample events
        events = [
            {
                "title": "National Hackathon 2026",
                "description": "24-hour coding challenge with exciting prizes.",
                "venue": "Computer Lab",
                "date": date(2026, 8, 18),
                "time": time(9, 0),
                "capacity": 300,
                "poster": "hackathon.jpg",
            },
            {
                "title": "Annual Sports Fest",
                "description": "Cricket, Football, Volleyball, Athletics and much more.",
                "venue": "Sports Ground",
                "date": date(2026, 9, 5),
                "time": time(8, 0),
                "capacity": 500,
                "poster": "sports_fest.jpg",
            },
            {
                "title": "Cultural Night",
                "description": "Dance, Music, Drama and Fashion Show.",
                "venue": "Open Auditorium",
                "date": date(2026, 9, 15),
                "time": time(18, 30),
                "capacity": 600,
                "poster": "cultural_night.jpg",
            },
            {
                "title": "Startup & Innovation Summit",
                "description": "Meet entrepreneurs and startup founders.",
                "venue": "Conference Hall",
                "date": date(2026, 9, 25),
                "time": time(11, 0),
                "capacity": 250,
                "poster": "startup_summit.jpg",
            },
            {
                "title": "Music Festival",
                "description": "Enjoy live bands, DJs, food stalls and entertainment.",
                "venue": "Main Stadium",
                "date": date(2026, 10, 10),
                "time": time(19, 0),
                "capacity": 1000,
                "poster": "music_festival.png",
            },
        ]

        created_count = 0
        updated_posters = 0

        for data in events:

            event, created = Event.objects.get_or_create(
                title=data["title"],
                defaults={
                    "description": data["description"],
                    "venue": data["venue"],
                    "date": data["date"],
                    "time": data["time"],
                    "capacity": data["capacity"],
                    "created_by": admin,
                },
            )

            if created:
                created_count += 1

            # Attach poster if not already attached
            if not event.poster:

                poster_path = os.path.join(
                    settings.MEDIA_ROOT,
                    "posters",
                    data["poster"]
                )

                if os.path.exists(poster_path):

                    with open(poster_path, "rb") as image:

                        event.poster.save(
                            data["poster"],
                            File(image),
                            save=True
                        )

                        updated_posters += 1

                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Poster not found: {poster_path}"
                        )
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nCreated {created_count} new event(s)"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Attached {updated_posters} poster(s)"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "\n✅ Sample events loaded successfully!"
            )
        )
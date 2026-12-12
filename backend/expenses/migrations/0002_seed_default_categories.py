from django.db import migrations


DEFAULT_CATEGORIES = [
    "Food",
    "Fuel",
    "Groceries",
    "Bills & Recharge",
    "Shopping",
    "Travel",
    "Medical",
    "Subscriptions",
    "Family",
    "Other",
]


def seed_defaults(apps, schema_editor):
    UserCategory = apps.get_model("expenses", "UserCategory")
    for name in DEFAULT_CATEGORIES:
        UserCategory.objects.get_or_create(
            name=name,
            user=None,
            defaults={"is_default": True},
        )


def unseed_defaults(apps, schema_editor):
    UserCategory = apps.get_model("expenses", "UserCategory")
    UserCategory.objects.filter(user__isnull=True, is_default=True).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("expenses", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_defaults, reverse_code=unseed_defaults),
    ]

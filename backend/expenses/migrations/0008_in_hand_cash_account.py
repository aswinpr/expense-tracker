from django.conf import settings
from django.db import migrations, models


def seed_in_hand_cash(apps, schema_editor):
    User = apps.get_model(settings.AUTH_USER_MODEL)
    PaymentAccount = apps.get_model("expenses", "PaymentAccount")

    for user in User.objects.all().iterator():
        if not PaymentAccount.objects.filter(
            user=user, name__iexact="In-Hand Cash"
        ).exists():
            PaymentAccount.objects.create(
                user=user,
                name="In-Hand Cash",
                account_category="cash",
                is_default=True,
            )


def reverse_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("expenses", "0007_merchant_tags_and_rules"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name="paymentaccount",
            name="account_category",
            field=models.CharField(
                choices=[
                    ("bank", "Bank"),
                    ("wallet", "Wallet"),
                    ("gift_card", "Gift Card"),
                    ("cash", "Cash"),
                    ("credit_card", "Credit Card"),
                    ("pay_later", "Pay Later"),
                ],
                default="bank",
                max_length=20,
            ),
        ),
        migrations.RunPython(seed_in_hand_cash, reverse_noop),
    ]

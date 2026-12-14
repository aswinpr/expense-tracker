from decimal import Decimal

import django.core.validators
import django.db.models.deletion
import django.db.models.functions.text
from django.conf import settings
from django.db import migrations, models


DEFAULT_ACCOUNTS_DATA = [
    ("SBI Bank Account", "bank"),
    ("Kotak Bank Account", "bank"),
    ("Amazon Pay Wallet", "wallet"),
    ("Amazon Gift Card", "gift_card"),
    ("ICICI Credit Card", "credit_card"),
    ("Amazon Pay Later", "pay_later"),
    ("Flipkart Pay Later", "pay_later"),
]

LEGACY_ACCOUNT_ALIASES = {
    "Amazon Pay Gift Card": "Amazon Gift Card",
}


def seed_accounts_and_link_transactions(apps, schema_editor):
    User = apps.get_model(settings.AUTH_USER_MODEL)
    PaymentAccount = apps.get_model("expenses", "PaymentAccount")
    Transaction = apps.get_model("expenses", "Transaction")

    for user in User.objects.all().iterator():
        account_map = {}
        for name, category in DEFAULT_ACCOUNTS_DATA:
            account, _ = PaymentAccount.objects.get_or_create(
                user=user,
                name=name,
                defaults={
                    "account_category": category,
                    "is_default": True,
                },
            )
            account_map[name.lower()] = account.id

        for tx in Transaction.objects.filter(user=user, account__isnull=True).iterator():
            raw_way = (tx.payment_way or "").strip()
            target_name = LEGACY_ACCOUNT_ALIASES.get(raw_way, raw_way)
            matched_id = account_map.get(target_name.lower())
            if matched_id is not None:
                Transaction.objects.filter(pk=tx.pk).update(account_id=matched_id)


def reverse_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("expenses", "0003_userpaymentway_alter_transaction_payment_way"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="PaymentAccount",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=50)),
                (
                    "account_category",
                    models.CharField(
                        choices=[
                            ("bank", "Bank"),
                            ("wallet", "Wallet"),
                            ("gift_card", "Gift Card"),
                            ("credit_card", "Credit Card"),
                            ("pay_later", "Pay Later"),
                        ],
                        default="bank",
                        max_length=20,
                    ),
                ),
                (
                    "opening_balance",
                    models.DecimalField(
                        decimal_places=2,
                        default=Decimal("0.00"),
                        max_digits=12,
                        validators=[
                            django.core.validators.MinValueValidator(Decimal("0.00"))
                        ],
                    ),
                ),
                (
                    "credit_limit",
                    models.DecimalField(
                        blank=True,
                        decimal_places=2,
                        max_digits=12,
                        null=True,
                        validators=[
                            django.core.validators.MinValueValidator(Decimal("0.00"))
                        ],
                    ),
                ),
                ("is_default", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="accounts",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-is_default", "id"],
            },
        ),
        migrations.AddConstraint(
            model_name="paymentaccount",
            constraint=models.UniqueConstraint(
                django.db.models.functions.text.Lower("name"),
                models.F("user"),
                name="uniq_payment_account_lower_name",
            ),
        ),
        migrations.CreateModel(
            name="BillRepayment",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "amount",
                    models.DecimalField(
                        decimal_places=2,
                        max_digits=12,
                        validators=[
                            django.core.validators.MinValueValidator(Decimal("0.01"))
                        ],
                    ),
                ),
                ("repayment_date", models.DateField()),
                ("notes", models.TextField(blank=True, default="")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "credit_account",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="repayments_received",
                        to="expenses.paymentaccount",
                    ),
                ),
                (
                    "source_account",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="repayments_paid",
                        to="expenses.paymentaccount",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="bill_repayments",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-repayment_date", "-created_at"],
            },
        ),
        migrations.AddField(
            model_name="transaction",
            name="account",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="transactions",
                to="expenses.paymentaccount",
            ),
        ),
        migrations.RunPython(
            seed_accounts_and_link_transactions,
            reverse_noop,
        ),
    ]

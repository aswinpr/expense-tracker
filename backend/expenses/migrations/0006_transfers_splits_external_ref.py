from decimal import Decimal

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("expenses", "0005_emi_plans"),
    ]

    operations = [
        migrations.AlterField(
            model_name="transaction",
            name="category",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="transactions",
                to="expenses.usercategory",
            ),
        ),
        migrations.AlterField(
            model_name="transaction",
            name="entry_type",
            field=models.CharField(
                choices=[
                    ("expense", "Expense"),
                    ("income", "Income"),
                    ("transfer", "Transfer"),
                ],
                default="expense",
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name="transaction",
            name="destination_account",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="incoming_transfers",
                to="expenses.paymentaccount",
            ),
        ),
        migrations.AddField(
            model_name="transaction",
            name="external_ref",
            field=models.CharField(
                blank=True, db_index=True, max_length=128, null=True
            ),
        ),
        migrations.AddConstraint(
            model_name="transaction",
            constraint=models.UniqueConstraint(
                condition=models.Q(("external_ref__isnull", False)),
                fields=("user", "external_ref"),
                name="uniq_tx_user_external_ref",
            ),
        ),
        migrations.CreateModel(
            name="TransactionSplit",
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
                (
                    "account",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="transaction_splits",
                        to="expenses.paymentaccount",
                    ),
                ),
                (
                    "transaction",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="splits",
                        to="expenses.transaction",
                    ),
                ),
            ],
            options={
                "ordering": ["id"],
            },
        ),
    ]

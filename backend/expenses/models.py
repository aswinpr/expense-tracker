from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower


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


class PaymentWay(models.TextChoices):
    GPAY_UPI = "GPay UPI", "GPay UPI"
    GPAY_REWARDS = "GPay Rewards", "GPay Rewards"
    AMAZON_PAY_UPI = "Amazon Pay UPI", "Amazon Pay UPI"
    AMAZON_PAY_LATER = "Amazon Pay Later", "Amazon Pay Later"
    AMAZON_PAY_WALLET = "Amazon Pay Wallet", "Amazon Pay Wallet"
    AMAZON_PAY_GIFT_CARD = "Amazon Pay Gift Card", "Amazon Pay Gift Card"
    DEBIT_CARD = "Debit Card", "Debit Card"
    ATM = "ATM", "ATM"
    ICICI_CREDIT_CARD = "ICICI Credit Card", "ICICI Credit Card"
    SEND_BY_BROTHER = "Send by Brother", "Send by Brother"
    SALARY = "Salary", "Salary"


INFLOW_PAYMENT_WAYS = frozenset({PaymentWay.SALARY, PaymentWay.SEND_BY_BROTHER})
CREDIT_PAYMENT_WAYS = frozenset(
    {PaymentWay.ICICI_CREDIT_CARD, PaymentWay.AMAZON_PAY_LATER}
)


class EntryType(models.TextChoices):
    EXPENSE = "expense", "Expense"
    INCOME = "income", "Income"


class UserCategory(models.Model):
    """Category ('For What') option: system defaults (user=None) or user-created."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="categories",
    )
    name = models.CharField(max_length=64)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_default", "name"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "user",
                condition=Q(user__isnull=False),
                name="uniq_user_category_lower_name",
            ),
            models.UniqueConstraint(
                Lower("name"),
                condition=Q(user__isnull=True),
                name="uniq_default_category_lower_name",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class UserPaymentWay(models.Model):
    """User-defined custom Payment Way option with default flow type."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payment_ways",
    )
    name = models.CharField(max_length=50)
    default_entry_type = models.CharField(
        max_length=16,
        choices=EntryType.choices,
        default=EntryType.EXPENSE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "user",
                name="uniq_user_payment_way_lower_name",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Transaction(models.Model):
    """Single dated personal expense or inflow entry in INR (₹)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    transaction_date = models.DateField()
    category = models.ForeignKey(
        UserCategory,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    payment_way = models.CharField(max_length=50)
    entry_type = models.CharField(
        max_length=16,
        choices=EntryType.choices,
        default=EntryType.EXPENSE,
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(
                fields=["user", "transaction_date", "payment_way", "category"],
                name="tx_user_date_pay_cat_idx",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.payment_way in INFLOW_PAYMENT_WAYS:
            self.entry_type = EntryType.INCOME
        elif self.user_id:
            custom_pw = UserPaymentWay.objects.filter(
                user_id=self.user_id, name=self.payment_way
            ).first()
            if custom_pw is not None:
                self.entry_type = custom_pw.default_entry_type
            elif self.entry_type not in (EntryType.EXPENSE, EntryType.INCOME):
                self.entry_type = EntryType.EXPENSE
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.transaction_date} | ₹{self.amount} | {self.payment_way}"

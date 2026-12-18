from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Length, Lower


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


DEFAULT_PAYMENT_WAYS = [
    "SBI Bank Account",
    "Kotak Bank Account",
    "Amazon Pay Wallet",
    "Amazon Gift Card",
    "In-Hand Cash",
    "ICICI Credit Card",
    "Amazon Pay Later",
    "Flipkart Pay Later",
]


INFLOW_PAYMENT_WAYS = frozenset({"Salary", "Send by Brother"})
CREDIT_PAYMENT_WAYS = frozenset(
    {"ICICI Credit Card", "Amazon Pay Later", "Flipkart Pay Later"}
)


class AccountCategory(models.TextChoices):
    BANK = "bank", "Bank"
    WALLET = "wallet", "Wallet"
    GIFT_CARD = "gift_card", "Gift Card"
    CASH = "cash", "Cash"
    CREDIT_CARD = "credit_card", "Credit Card"
    PAY_LATER = "pay_later", "Pay Later"


LIQUID_ACCOUNT_CATEGORIES = frozenset(
    {
        AccountCategory.BANK,
        AccountCategory.WALLET,
        AccountCategory.GIFT_CARD,
        AccountCategory.CASH,
    }
)
CREDIT_ACCOUNT_CATEGORIES = frozenset(
    {AccountCategory.CREDIT_CARD, AccountCategory.PAY_LATER}
)

DEFAULT_ACCOUNTS = [
    ("SBI Bank Account", AccountCategory.BANK),
    ("Kotak Bank Account", AccountCategory.BANK),
    ("Amazon Pay Wallet", AccountCategory.WALLET),
    ("Amazon Gift Card", AccountCategory.GIFT_CARD),
    ("In-Hand Cash", AccountCategory.CASH),
    ("ICICI Credit Card", AccountCategory.CREDIT_CARD),
    ("Amazon Pay Later", AccountCategory.PAY_LATER),
    ("Flipkart Pay Later", AccountCategory.PAY_LATER),
]

LEGACY_ACCOUNT_ALIASES = {
    "Amazon Pay Gift Card": "Amazon Gift Card",
}


class EntryType(models.TextChoices):
    EXPENSE = "expense", "Expense"
    INCOME = "income", "Income"
    TRANSFER = "transfer", "Transfer"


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


class PaymentAccount(models.Model):
    """User-scoped financial account (bank, wallet, gift card, credit card, pay later)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="accounts",
    )
    name = models.CharField(max_length=50)
    account_category = models.CharField(
        max_length=20,
        choices=AccountCategory.choices,
        default=AccountCategory.BANK,
    )
    opening_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    credit_limit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_default", "id"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "user",
                name="uniq_payment_account_lower_name",
            ),
        ]

    @property
    def is_credit(self) -> bool:
        return self.account_category in CREDIT_ACCOUNT_CATEGORIES

    def __str__(self) -> str:
        return f"{self.name} ({self.account_category})"


class BillRepayment(models.Model):
    """Repayment toward a credit card or pay-later account, optionally funded from a liquid account."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bill_repayments",
    )
    credit_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.CASCADE,
        related_name="repayments_received",
    )
    source_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="repayments_paid",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    repayment_date = models.DateField()
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-repayment_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.repayment_date} | ₹{self.amount} -> {self.credit_account.name}"


def ensure_default_accounts_for_user(user) -> None:
    """Idempotently seed the 7 default PaymentAccount rows for a user."""
    if user is None or not getattr(user, "is_authenticated", True):
        return
    existing_lower = {
        name.lower()
        for name in PaymentAccount.objects.filter(user=user).values_list(
            "name", flat=True
        )
    }
    to_create = [
        PaymentAccount(
            user=user,
            name=name,
            account_category=category,
            is_default=True,
        )
        for name, category in DEFAULT_ACCOUNTS
        if name.lower() not in existing_lower
    ]
    if to_create:
        PaymentAccount.objects.bulk_create(to_create)


def resolve_account_for_payment_way(user_id: int, payment_way: str):
    """Return matching PaymentAccount for a payment_way (including legacy aliases)."""
    if not user_id or not payment_way:
        return None
    target_name = LEGACY_ACCOUNT_ALIASES.get(payment_way.strip(), payment_way.strip())
    return PaymentAccount.objects.filter(
        user_id=user_id, name__iexact=target_name
    ).first()


class EMIStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class EMIPlan(models.Model):
    """Monthly EMI installment plan linked to a Credit Card or Pay-Later account."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="emi_plans",
    )
    account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.CASCADE,
        related_name="emi_plans",
    )
    source_transaction = models.OneToOneField(
        "Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="emi_plan",
    )
    title = models.CharField(max_length=120, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    principal_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    processing_fee = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    tenure_months = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    monthly_emi = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    start_date = models.DateField()
    status = models.CharField(
        max_length=16,
        choices=EMIStatus.choices,
        default=EMIStatus.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title or self.account.name} | ₹{self.principal_amount} ({self.tenure_months}m)"


class EMIInstallment(models.Model):
    """Single monthly installment row belonging to an EMIPlan."""

    emi_plan = models.ForeignKey(
        EMIPlan,
        on_delete=models.CASCADE,
        related_name="installments",
    )
    installment_number = models.PositiveIntegerField()
    due_date = models.DateField()
    principal_component = models.DecimalField(max_digits=12, decimal_places=2)
    interest_component = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    fee_component = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    paid_date = models.DateField(null=True, blank=True)
    paid_from_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="emi_payments_made",
    )
    payment_transaction = models.ForeignKey(
        "Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="emi_installment_payments",
    )

    class Meta:
        ordering = ["installment_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["emi_plan", "installment_number"],
                name="uniq_emi_plan_installment_number",
            ),
        ]

    def __str__(self) -> str:
        return f"EMI #{self.installment_number} ({self.due_date}) | ₹{self.total_amount}"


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


class PaymentAccount(models.Model):
    """User-scoped financial account (bank, wallet, gift card, credit card, pay later)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="accounts",
    )
    name = models.CharField(max_length=50)
    account_category = models.CharField(
        max_length=20,
        choices=AccountCategory.choices,
        default=AccountCategory.BANK,
    )
    opening_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    credit_limit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_default", "id"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "user",
                name="uniq_payment_account_lower_name",
            ),
        ]

    @property
    def is_credit(self) -> bool:
        return self.account_category in CREDIT_ACCOUNT_CATEGORIES

    def __str__(self) -> str:
        return f"{self.name} ({self.account_category})"


class BillRepayment(models.Model):
    """Repayment toward a credit card or pay-later account, optionally funded from a liquid account."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bill_repayments",
    )
    credit_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.CASCADE,
        related_name="repayments_received",
    )
    source_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="repayments_paid",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    repayment_date = models.DateField()
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-repayment_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.repayment_date} | ₹{self.amount} -> {self.credit_account.name}"


def ensure_default_accounts_for_user(user) -> None:
    """Idempotently seed the 7 default PaymentAccount rows for a user."""
    if user is None or not getattr(user, "is_authenticated", True):
        return
    existing_lower = {
        name.lower()
        for name in PaymentAccount.objects.filter(user=user).values_list(
            "name", flat=True
        )
    }
    to_create = [
        PaymentAccount(
            user=user,
            name=name,
            account_category=category,
            is_default=True,
        )
        for name, category in DEFAULT_ACCOUNTS
        if name.lower() not in existing_lower
    ]
    if to_create:
        PaymentAccount.objects.bulk_create(to_create)


def resolve_account_for_payment_way(user_id: int, payment_way: str):
    """Return matching PaymentAccount for a payment_way (including legacy aliases)."""
    if not user_id or not payment_way:
        return None
    target_name = LEGACY_ACCOUNT_ALIASES.get(payment_way.strip(), payment_way.strip())
    return PaymentAccount.objects.filter(
        user_id=user_id, name__iexact=target_name
    ).first()


class EMIStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class EMIPlan(models.Model):
    """Monthly EMI installment plan linked to a Credit Card or Pay-Later account."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="emi_plans",
    )
    account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.CASCADE,
        related_name="emi_plans",
    )
    source_transaction = models.OneToOneField(
        "Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="emi_plan",
    )
    title = models.CharField(max_length=120, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    principal_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    processing_fee = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    tenure_months = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    monthly_emi = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    start_date = models.DateField()
    status = models.CharField(
        max_length=16,
        choices=EMIStatus.choices,
        default=EMIStatus.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title or self.account.name} | ₹{self.principal_amount} ({self.tenure_months}m)"


class EMIInstallment(models.Model):
    """Single monthly installment row belonging to an EMIPlan."""

    emi_plan = models.ForeignKey(
        EMIPlan,
        on_delete=models.CASCADE,
        related_name="installments",
    )
    installment_number = models.PositiveIntegerField()
    due_date = models.DateField()
    principal_component = models.DecimalField(max_digits=12, decimal_places=2)
    interest_component = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    fee_component = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    paid_date = models.DateField(null=True, blank=True)
    paid_from_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="emi_payments_made",
    )
    payment_transaction = models.ForeignKey(
        "Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="emi_installment_payments",
    )

    class Meta:
        ordering = ["installment_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["emi_plan", "installment_number"],
                name="uniq_emi_plan_installment_number",
            ),
        ]

    def __str__(self) -> str:
        return f"EMI #{self.installment_number} ({self.due_date}) | ₹{self.total_amount}"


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
        null=True,
        blank=True,
        related_name="transactions",
    )
    payment_way = models.CharField(max_length=50)
    account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
    )
    destination_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incoming_transfers",
    )
    external_ref = models.CharField(
        max_length=128, null=True, blank=True, db_index=True
    )
    merchant_tag = models.CharField(
        max_length=100, null=True, blank=True, db_index=True
    )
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
        constraints = [
            models.UniqueConstraint(
                fields=["user", "external_ref"],
                condition=Q(external_ref__isnull=False),
                name="uniq_tx_user_external_ref",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.entry_type == EntryType.TRANSFER:
            pass
        elif self.payment_way in INFLOW_PAYMENT_WAYS:
            self.entry_type = EntryType.INCOME
        elif self.user_id:
            custom_pw = UserPaymentWay.objects.filter(
                user_id=self.user_id, name=self.payment_way
            ).first()
            if custom_pw is not None:
                self.entry_type = custom_pw.default_entry_type
            elif self.entry_type not in (EntryType.EXPENSE, EntryType.INCOME):
                self.entry_type = EntryType.EXPENSE
        if self.user_id and self.account_id is None and self.payment_way and not getattr(self, "_skip_auto_account", False):
            matched_account = resolve_account_for_payment_way(
                self.user_id, self.payment_way
            )
            if matched_account is not None:
                self.account = matched_account
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.transaction_date} | ₹{self.amount} | {self.payment_way}"


class TransactionSplit(models.Model):
    """Per-account allocation when a single transaction is split across multiple accounts."""

    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name="splits",
    )
    account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.CASCADE,
        related_name="transaction_splits",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.account.name}: ₹{self.amount}"


class MerchantTagRule(models.Model):
    """User-scoped auto-tagging rule mapping a raw narration keyword to clean merchant/category/account."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="merchant_rules",
    )
    keyword = models.CharField(max_length=100)
    clean_merchant_name = models.CharField(max_length=100, blank=True, default="")
    category = models.ForeignKey(
        UserCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="merchant_rules",
    )
    default_account = models.ForeignKey(
        PaymentAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="merchant_rules",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                Lower("keyword"),
                "user",
                name="uniq_merchant_rule_lower_keyword",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.keyword} -> {self.clean_merchant_name or (self.category.name if self.category else '')}"


def find_matching_merchant_rule(user, text: str):
    """Return the most specific active MerchantTagRule matching `text` (case-insensitive)."""
    if not user or not getattr(user, "is_authenticated", True) or not text:
        return None
    low = text.lower()
    rules = (
        MerchantTagRule.objects.filter(user=user, is_active=True)
        .select_related("category", "default_account")
        .annotate(kw_len=Length("keyword"))
        .order_by("-kw_len", "-created_at")
    )
    for rule in rules:
        if rule.keyword.lower() in low:
            return rule
    return None

from decimal import Decimal

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from rest_framework import serializers

from datetime import date

from .models import (
    CREDIT_ACCOUNT_CATEGORIES,
    DEFAULT_PAYMENT_WAYS,
    INFLOW_PAYMENT_WAYS,
    AccountCategory,
    BillRepayment,
    EMIInstallment,
    EMIPlan,
    EMIStatus,
    EntryType,
    MerchantTagRule,
    PaymentAccount,
    Transaction,
    TransactionSplit,
    UserCategory,
    UserPaymentWay,
    find_matching_merchant_rule,
    resolve_account_for_payment_way,
)


class UserSerializer(serializers.ModelSerializer):
    """Public representation of an authenticated user."""

    class Meta:
        model = User
        fields = ("id", "username", "email")
        read_only_fields = ("id", "username", "email")


class RegisterSerializer(serializers.ModelSerializer):
    """Validates and creates a new user account with unique email and username."""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return normalized

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"].strip(),
            email=validated_data["email"],
            password=validated_data["password"],
        )


class UserCategorySerializer(serializers.ModelSerializer):
    """Validates system-default and user-scoped 'For What' categories."""

    class Meta:
        model = UserCategory
        fields = ("id", "name", "is_default", "created_at")
        read_only_fields = ("id", "is_default", "created_at")

    def validate_name(self, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise serializers.ValidationError("Category name cannot be empty.")
        request = self.context.get("request")
        user = getattr(request, "user", None)
        exists = UserCategory.objects.filter(
            Q(user__isnull=True) | Q(user=user),
            name__iexact=trimmed,
        ).exists()
        if exists:
            raise serializers.ValidationError(
                f"Category '{trimmed}' already exists."
            )
        return trimmed

    def create(self, validated_data):
        request = self.context["request"]
        return UserCategory.objects.create(
            user=request.user,
            name=validated_data["name"],
            is_default=False,
        )


class UserPaymentWaySerializer(serializers.ModelSerializer):
    """Validates and serializes user-defined custom Payment Way options."""

    is_default = serializers.SerializerMethodField()
    name = serializers.CharField(max_length=50, trim_whitespace=True)
    default_entry_type = serializers.ChoiceField(
        choices=EntryType.choices, required=False, default=EntryType.EXPENSE
    )

    class Meta:
        model = UserPaymentWay
        fields = ("id", "name", "default_entry_type", "is_default", "created_at")
        read_only_fields = ("id", "is_default", "created_at")

    def get_is_default(self, obj) -> bool:
        return False

    def validate_name(self, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise serializers.ValidationError("Payment way name cannot be empty.")
        if len(trimmed) > 50:
            raise serializers.ValidationError(
                "Payment way name cannot exceed 50 characters."
            )
        if any(default_name.lower() == trimmed.lower() for default_name in DEFAULT_PAYMENT_WAYS):
            raise serializers.ValidationError(
                f"Payment way '{trimmed}' already exists as a built-in option."
            )
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if UserPaymentWay.objects.filter(user=user, name__iexact=trimmed).exists():
            raise serializers.ValidationError(
                f"Payment way '{trimmed}' already exists."
            )
        return trimmed

    def create(self, validated_data):
        return UserPaymentWay.objects.create(
            user=self.context["request"].user,
            name=validated_data["name"],
            default_entry_type=validated_data.get(
                "default_entry_type", EntryType.EXPENSE
            ),
        )


class TransactionSplitSerializer(serializers.ModelSerializer):
    """Serializes a single split-payment leg on a Transaction."""

    account_name = serializers.CharField(source="account.name", read_only=True)

    class Meta:
        model = TransactionSplit
        fields = ("id", "account", "account_name", "amount")
        read_only_fields = ("id", "account_name")


class TransactionSerializer(serializers.ModelSerializer):
    """Validates and serializes personal expense/inflow/transfer transactions with exact Decimal(12, 2)."""

    category = serializers.PrimaryKeyRelatedField(
        queryset=UserCategory.objects.all(), required=False, allow_null=True
    )
    category_name = serializers.SerializerMethodField()
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    payment_way = serializers.CharField(max_length=50, required=False, allow_blank=True)
    source_account = serializers.PrimaryKeyRelatedField(
        queryset=PaymentAccount.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    destination_account = serializers.PrimaryKeyRelatedField(
        queryset=PaymentAccount.objects.all(), required=False, allow_null=True
    )
    destination_account_name = serializers.CharField(
        source="destination_account.name", read_only=True, default=None
    )
    entry_type = serializers.ChoiceField(
        choices=EntryType.choices, required=False
    )
    apply_auto_tag = serializers.BooleanField(
        required=False, default=False, write_only=True
    )
    emi_plan_id = serializers.SerializerMethodField()
    splits = TransactionSplitSerializer(many=True, required=False)

    class Meta:
        model = Transaction
        fields = (
            "id",
            "amount",
            "transaction_date",
            "category",
            "category_name",
            "payment_way",
            "account",
            "source_account",
            "destination_account",
            "destination_account_name",
            "external_ref",
            "merchant_tag",
            "entry_type",
            "apply_auto_tag",
            "emi_plan_id",
            "splits",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "account",
            "destination_account_name",
            "emi_plan_id",
            "created_at",
            "updated_at",
        )

    def get_category_name(self, obj) -> str:
        if obj.category is not None:
            return obj.category.name
        if obj.entry_type == EntryType.TRANSFER:
            return "Transfer"
        return ""

    def get_emi_plan_id(self, obj):
        try:
            return obj.emi_plan.id
        except EMIPlan.DoesNotExist:
            return None

    def validate_payment_way(self, value: str) -> str:
        trimmed = (value or "").strip()
        if not trimmed:
            return ""
        if len(trimmed) > 50:
            raise serializers.ValidationError(
                "Payment way cannot exceed 50 characters."
            )
        if trimmed in DEFAULT_PAYMENT_WAYS:
            return trimmed
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False):
            if UserPaymentWay.objects.filter(user=user, name=trimmed).exists():
                return trimmed
            if PaymentAccount.objects.filter(user=user, name=trimmed).exists():
                return trimmed
            if Transaction.objects.filter(user=user, payment_way=trimmed).exists():
                return trimmed
        if self.instance is not None:
            is_legacy = self.instance.payment_way not in DEFAULT_PAYMENT_WAYS and not (
                user is not None
                and getattr(user, "is_authenticated", False)
                and (
                    UserPaymentWay.objects.filter(
                        user=user, name=self.instance.payment_way
                    ).exists()
                    or PaymentAccount.objects.filter(
                        user=user, name=self.instance.payment_way
                    ).exists()
                )
            )
            if is_legacy:
                return trimmed
        raise serializers.ValidationError(
            f"'{trimmed}' is not a valid payment way for your account."
        )

    def _resolve_entry_type(self, payment_way: str, user) -> str:
        if payment_way in INFLOW_PAYMENT_WAYS:
            return EntryType.INCOME
        custom = UserPaymentWay.objects.filter(user=user, name=payment_way).first()
        if custom is not None:
            return custom.default_entry_type
        return EntryType.EXPENSE

    def validate_category(self, category: UserCategory | None):
        if category is None:
            return None
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not category.is_default and category.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                "Selected category is not available for your account."
            )
        return category

    def validate(self, attrs):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        user_id = getattr(user, "id", None)

        entry_type = attrs.get(
            "entry_type", getattr(self.instance, "entry_type", None)
        )
        splits = attrs.get("splits")

        if entry_type == EntryType.TRANSFER:
            src = attrs.get("source_account")
            if src is None and attrs.get("payment_way"):
                src = resolve_account_for_payment_way(user_id, attrs["payment_way"])
            if src is None and self.instance is not None:
                src = self.instance.account
            dst = attrs.get(
                "destination_account",
                getattr(self.instance, "destination_account", None),
            )
            if src is None or src.user_id != user_id:
                raise serializers.ValidationError(
                    {"source_account": "A valid source account is required for transfers."}
                )
            if dst is None or dst.user_id != user_id:
                raise serializers.ValidationError(
                    {"destination_account": "A valid destination account is required for transfers."}
                )
            if src.id == dst.id:
                raise serializers.ValidationError(
                    {"destination_account": "Source and destination accounts cannot be the same."}
                )
            attrs["_resolved_source_account"] = src
            attrs["destination_account"] = dst
            attrs["payment_way"] = src.name
            return attrs

        # Standard expense/income or split payment
        cat = attrs.get("category", getattr(self.instance, "category", None))
        if cat is None:
            raise serializers.ValidationError(
                {"category": "Please select a category."}
            )

        if splits:
            seen_ids = set()
            total_split = Decimal("0.00")
            for item in splits:
                acc = item["account"]
                if acc.user_id != user_id:
                    raise serializers.ValidationError(
                        {"splits": "All split accounts must belong to your account."}
                    )
                if acc.id in seen_ids:
                    raise serializers.ValidationError(
                        {"splits": "Cannot use the same account twice in a split payment."}
                    )
                seen_ids.add(acc.id)
                total_split += item["amount"]
            tx_amount = attrs.get("amount", getattr(self.instance, "amount", None))
            if tx_amount is not None and total_split != tx_amount:
                raise serializers.ValidationError(
                    {
                        "splits": f"Split amounts ({total_split:.2f}) must equal transaction amount ({tx_amount:.2f})."
                    }
                )
            joined = " + ".join(s["account"].name for s in splits)
            attrs["payment_way"] = joined[:50] if len(joined) <= 50 else "Split Payment"
        else:
            pw = attrs.get("payment_way", getattr(self.instance, "payment_way", ""))
            if not pw:
                raise serializers.ValidationError(
                    {"payment_way": "Payment way is required."}
                )

        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        splits_data = validated_data.pop("splits", None)
        validated_data.pop("source_account", None)
        resolved_src = validated_data.pop("_resolved_source_account", None)
        apply_auto_tag = validated_data.pop("apply_auto_tag", False)

        validated_data["user"] = user
        if validated_data.get("entry_type") == EntryType.TRANSFER:
            validated_data["account"] = resolved_src
            return super().create(validated_data)

        rule = find_matching_merchant_rule(user, validated_data.get("notes", ""))
        if rule is not None:
            if not validated_data.get("merchant_tag") and rule.clean_merchant_name:
                validated_data["merchant_tag"] = rule.clean_merchant_name
            if apply_auto_tag and rule.category is not None:
                validated_data["category"] = rule.category
            if apply_auto_tag and rule.default_account is not None and not splits_data:
                validated_data["payment_way"] = rule.default_account.name

        if "entry_type" not in validated_data:
            validated_data["entry_type"] = self._resolve_entry_type(
                validated_data["payment_way"], user
            )

        if splits_data:
            tx = Transaction(**validated_data)
            tx._skip_auto_account = True
            tx.account = None
            tx.save()
            TransactionSplit.objects.bulk_create(
                [
                    TransactionSplit(
                        transaction=tx,
                        account=item["account"],
                        amount=item["amount"],
                    )
                    for item in splits_data
                ]
            )
            return tx

        validated_data["account"] = resolve_account_for_payment_way(
            user.id, validated_data["payment_way"]
        )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        splits_data = validated_data.pop("splits", None)
        validated_data.pop("source_account", None)
        resolved_src = validated_data.pop("_resolved_source_account", None)

        if validated_data.get("entry_type", instance.entry_type) == EntryType.TRANSFER:
            if resolved_src is not None:
                validated_data["account"] = resolved_src
            return super().update(instance, validated_data)

        payment_way = validated_data.get("payment_way", instance.payment_way)
        if "entry_type" not in validated_data and not splits_data:
            validated_data["entry_type"] = self._resolve_entry_type(
                payment_way, instance.user
            )

        if splits_data is not None:
            for attr, val in validated_data.items():
                setattr(instance, attr, val)
            instance._skip_auto_account = True
            instance.account = None
            instance.save()
            instance.splits.all().delete()
            TransactionSplit.objects.bulk_create(
                [
                    TransactionSplit(
                        transaction=instance,
                        account=item["account"],
                        amount=item["amount"],
                    )
                    for item in splits_data
                ]
            )
            return instance

        if "payment_way" in validated_data:
            validated_data["account"] = resolve_account_for_payment_way(
                instance.user_id, payment_way
            )
        return super().update(instance, validated_data)


def _fmt_dec(val: Decimal | None) -> str | None:
    if val is None:
        return None
    return f"{val:.2f}"


class PaymentAccountSerializer(serializers.ModelSerializer):
    """Serializes PaymentAccount with live PostgreSQL-aggregated balances and credit metrics."""

    name = serializers.CharField(max_length=50, trim_whitespace=True)
    account_category = serializers.ChoiceField(
        choices=AccountCategory.choices, required=False, default=AccountCategory.BANK
    )
    opening_balance = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )
    credit_limit = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        allow_null=True,
    )
    is_credit = serializers.SerializerMethodField()
    total_inflows = serializers.SerializerMethodField()
    total_outflows = serializers.SerializerMethodField()
    repayments_paid = serializers.SerializerMethodField()
    repayments_received = serializers.SerializerMethodField()
    current_balance = serializers.SerializerMethodField()
    used_amount = serializers.SerializerMethodField()
    available_credit = serializers.SerializerMethodField()
    utilization_percent = serializers.SerializerMethodField()

    class Meta:
        model = PaymentAccount
        fields = (
            "id",
            "name",
            "account_category",
            "is_credit",
            "opening_balance",
            "credit_limit",
            "total_inflows",
            "total_outflows",
            "repayments_paid",
            "repayments_received",
            "current_balance",
            "used_amount",
            "available_credit",
            "utilization_percent",
            "is_default",
            "created_at",
        )
        read_only_fields = ("id", "is_default", "created_at")

    def validate_name(self, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise serializers.ValidationError("Account name cannot be empty.")
        if len(trimmed) > 50:
            raise serializers.ValidationError(
                "Account name cannot exceed 50 characters."
            )
        request = self.context.get("request")
        user = getattr(request, "user", None)
        qs = PaymentAccount.objects.filter(user=user, name__iexact=trimmed)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                f"Account '{trimmed}' already exists."
            )
        return trimmed

    def _agg(self, obj, attr: str) -> Decimal:
        val = getattr(obj, attr, None)
        return val if val is not None else Decimal("0.00")

    def get_is_credit(self, obj) -> bool:
        return obj.account_category in CREDIT_ACCOUNT_CATEGORIES

    def get_total_inflows(self, obj) -> str:
        return _fmt_dec(self._agg(obj, "agg_inflows"))

    def get_total_outflows(self, obj) -> str:
        return _fmt_dec(self._agg(obj, "agg_outflows"))

    def get_repayments_paid(self, obj) -> str:
        return _fmt_dec(self._agg(obj, "agg_repayments_paid"))

    def get_repayments_received(self, obj) -> str:
        return _fmt_dec(self._agg(obj, "agg_repayments_received"))

    def get_current_balance(self, obj) -> str | None:
        if obj.account_category in CREDIT_ACCOUNT_CATEGORIES:
            return None
        balance = (
            obj.opening_balance
            + self._agg(obj, "agg_inflows")
            + self._agg(obj, "agg_splits_in")
            + self._agg(obj, "agg_transfers_in")
            - self._agg(obj, "agg_outflows")
            - self._agg(obj, "agg_splits_out")
            - self._agg(obj, "agg_transfers_out")
            - self._agg(obj, "agg_repayments_paid")
            - self._agg(obj, "agg_emi_principal_paid")
        )
        return _fmt_dec(balance)

    def _calc_used(self, obj) -> Decimal:
        unbilled_regular = (
            (self._agg(obj, "agg_outflows") + self._agg(obj, "agg_splits_out"))
            - (
                self._agg(obj, "agg_inflows")
                + self._agg(obj, "agg_splits_in")
                + self._agg(obj, "agg_repayments_received")
                + self._agg(obj, "agg_transfers_in")
            )
        )
        remaining_emi = self._agg(obj, "agg_emi_principal")
        return unbilled_regular + remaining_emi

    def get_used_amount(self, obj) -> str | None:
        if obj.account_category not in CREDIT_ACCOUNT_CATEGORIES:
            return None
        return _fmt_dec(self._calc_used(obj))

    def get_available_credit(self, obj) -> str | None:
        if obj.account_category not in CREDIT_ACCOUNT_CATEGORIES:
            return None
        if obj.credit_limit is None:
            return None
        return _fmt_dec(obj.credit_limit - self._calc_used(obj))

    def get_utilization_percent(self, obj) -> str | None:
        if obj.account_category not in CREDIT_ACCOUNT_CATEGORIES:
            return None
        if obj.credit_limit is None or obj.credit_limit <= Decimal("0.00"):
            return None
        used = max(Decimal("0.00"), self._calc_used(obj))
        pct = (used / obj.credit_limit) * Decimal("100.00")
        return f"{pct:.2f}"


class BillRepaymentSerializer(serializers.ModelSerializer):
    """Validates and serializes credit card / pay-later bill repayments."""

    credit_account_name = serializers.CharField(
        source="credit_account.name", read_only=True
    )
    source_account_name = serializers.CharField(
        source="source_account.name", read_only=True, default=None
    )
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )

    class Meta:
        model = BillRepayment
        fields = (
            "id",
            "credit_account",
            "credit_account_name",
            "source_account",
            "source_account_name",
            "amount",
            "repayment_date",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "credit_account", "created_at")

    def validate_source_account(self, account):
        if account is None:
            return None
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if account.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                "Selected source account is not available for your account."
            )
        if account.account_category in CREDIT_ACCOUNT_CATEGORIES:
            raise serializers.ValidationError(
                "Source account must be a Bank, Wallet, or Gift Card account."
            )
        return account


class EMIInstallmentSerializer(serializers.ModelSerializer):
    """Serializes a single monthly EMI installment."""

    paid_from_account_name = serializers.CharField(
        source="paid_from_account.name", read_only=True, default=None
    )

    class Meta:
        model = EMIInstallment
        fields = (
            "id",
            "installment_number",
            "due_date",
            "principal_component",
            "interest_component",
            "fee_component",
            "total_amount",
            "is_paid",
            "paid_date",
            "paid_from_account",
            "paid_from_account_name",
            "payment_transaction",
        )


class EMIPlanSerializer(serializers.ModelSerializer):
    """Serializes an EMI plan with its full installment schedule and live progress."""

    account_name = serializers.CharField(source="account.name", read_only=True)
    installments = EMIInstallmentSerializer(many=True, read_only=True)
    paid_count = serializers.SerializerMethodField()
    remaining_principal = serializers.SerializerMethodField()
    next_due_date = serializers.SerializerMethodField()

    class Meta:
        model = EMIPlan
        fields = (
            "id",
            "account",
            "account_name",
            "source_transaction",
            "title",
            "notes",
            "principal_amount",
            "interest_rate",
            "processing_fee",
            "tenure_months",
            "monthly_emi",
            "start_date",
            "status",
            "paid_count",
            "remaining_principal",
            "next_due_date",
            "installments",
            "created_at",
        )

    def get_paid_count(self, obj) -> int:
        return sum(1 for inst in obj.installments.all() if inst.is_paid)

    def get_remaining_principal(self, obj) -> str:
        if obj.status != EMIStatus.ACTIVE:
            return "0.00"
        rem = sum(
            (inst.principal_component for inst in obj.installments.all() if not inst.is_paid),
            Decimal("0.00"),
        )
        return _fmt_dec(rem)

    def get_next_due_date(self, obj) -> str | None:
        for inst in obj.installments.all():
            if not inst.is_paid:
                return inst.due_date.isoformat()
        return None


class ConvertToEMISerializer(serializers.Serializer):
    """Validates parameters for converting an existing credit/pay-later transaction to EMI."""

    tenure_months = serializers.IntegerField(min_value=1, max_value=120)
    interest_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )
    processing_fee = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )
    flat_monthly_emi = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
        required=False,
        allow_null=True,
        default=None,
    )
    start_date = serializers.DateField(required=False)
    title = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    notes = serializers.CharField(required=False, allow_blank=True, default="")


class CreateEMISerializer(ConvertToEMISerializer):
    """Validates direct creation of a new Credit Card / Pay-Later purchase + EMI plan."""

    account = serializers.PrimaryKeyRelatedField(
        queryset=PaymentAccount.objects.all(), required=False
    )
    payment_way = serializers.CharField(max_length=50, required=False)
    category = serializers.PrimaryKeyRelatedField(queryset=UserCategory.objects.all())
    principal_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=Decimal("0.01")
    )
    transaction_date = serializers.DateField(required=False, default=date.today)

    def validate(self, attrs):
        request = self.context.get("request")
        user = getattr(request, "user", None)

        cat = attrs["category"]
        if not cat.is_default and cat.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                {"category": "Selected category is not available for your account."}
            )

        account = attrs.get("account")
        if account is None and attrs.get("payment_way"):
            account = resolve_account_for_payment_way(
                getattr(user, "id", None), attrs["payment_way"]
            )
        if account is None or account.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                {"account": "A valid Credit Card or Pay Later account is required."}
            )
        if account.account_category not in CREDIT_ACCOUNT_CATEGORIES:
            raise serializers.ValidationError(
                {"account": "EMI plans can only be created for Credit Card or Pay Later accounts."}
            )
        attrs["account"] = account
        if "start_date" not in attrs:
            attrs["start_date"] = attrs["transaction_date"]
        return attrs


class PayInstallmentSerializer(serializers.Serializer):
    """Validates marking an EMI installment as paid."""

    installment_id = serializers.IntegerField(required=False, allow_null=True)
    paid_from_account = serializers.PrimaryKeyRelatedField(
        queryset=PaymentAccount.objects.all(),
        required=False,
        allow_null=True,
    )
    paid_date = serializers.DateField(required=False, default=date.today)

    def validate_paid_from_account(self, account):
        if account is None:
            return None
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if account.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                "Selected paying account is not available for your account."
            )
        if account.account_category in CREDIT_ACCOUNT_CATEGORIES:
            raise serializers.ValidationError(
                "Paying account must be a Bank, Wallet, or Gift Card account."
            )
        return account


class MerchantTagRuleSerializer(serializers.ModelSerializer):
    """Validates and serializes user-owned MerchantTagRule auto-tagging rules."""

    category_name = serializers.CharField(
        source="category.name", read_only=True, default=None
    )
    default_account_name = serializers.CharField(
        source="default_account.name", read_only=True, default=None
    )
    keyword = serializers.CharField(max_length=100, trim_whitespace=True)
    clean_merchant_name = serializers.CharField(
        max_length=100, required=False, allow_blank=True, default=""
    )

    class Meta:
        model = MerchantTagRule
        fields = (
            "id",
            "keyword",
            "clean_merchant_name",
            "category",
            "category_name",
            "default_account",
            "default_account_name",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "category_name", "default_account_name", "created_at")

    def validate_keyword(self, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise serializers.ValidationError("Keyword cannot be empty.")
        request = self.context.get("request")
        user = getattr(request, "user", None)
        qs = MerchantTagRule.objects.filter(user=user, keyword__iexact=trimmed)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                f"Auto-tag rule for '{trimmed}' already exists."
            )
        return trimmed

    def validate_category(self, category):
        if category is None:
            return None
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not category.is_default and category.user_id != getattr(user, "id", None):
            raise serializers.ValidationError("Selected category is not available.")
        return category

    def validate_default_account(self, account):
        if account is None:
            return None
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if account.user_id != getattr(user, "id", None):
            raise serializers.ValidationError("Selected account is not available.")
        return account


class BulkUpdateSerializer(serializers.Serializer):
    """Validates bulk transaction tag/category/account/note updates."""

    transaction_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        default=list,
    )
    apply_to_filtered = serializers.BooleanField(required=False, default=False)
    filters = serializers.DictField(required=False, default=dict)
    category_id = serializers.IntegerField(required=False, allow_null=True)
    merchant_tag = serializers.CharField(
        max_length=100, required=False, allow_blank=True, allow_null=True
    )
    account_id = serializers.IntegerField(required=False, allow_null=True)
    note_mode = serializers.ChoiceField(
        choices=("append", "replace", ""), required=False, default=""
    )
    note_text = serializers.CharField(required=False, allow_blank=True, default="")
    save_rule_keyword = serializers.CharField(
        max_length=100, required=False, allow_blank=True, default=""
    )


class BulkDeleteSerializer(serializers.Serializer):
    """Validates bulk transaction deletion by explicit IDs or active filters."""

    transaction_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        default=list,
    )
    apply_to_filtered = serializers.BooleanField(required=False, default=False)
    filters = serializers.DictField(required=False, default=dict)


class CashReconcileSerializer(serializers.Serializer):
    """Validates physical cash count reconciliation input."""

    actual_balance = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=Decimal("0.00")
    )
    create_adjustment = serializers.BooleanField(required=False, default=True)
    transaction_date = serializers.DateField(required=False)
    notes = serializers.CharField(
        max_length=255, required=False, allow_blank=True, default=""
    )

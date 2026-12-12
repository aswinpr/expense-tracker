from decimal import Decimal

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from rest_framework import serializers

from .models import (
    INFLOW_PAYMENT_WAYS,
    EntryType,
    PaymentWay,
    Transaction,
    UserCategory,
    UserPaymentWay,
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
        if any(default_name.lower() == trimmed.lower() for default_name in PaymentWay.values):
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


class TransactionSerializer(serializers.ModelSerializer):
    """Validates and serializes personal expense/inflow transactions with exact Decimal(12, 2)."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    payment_way = serializers.CharField(max_length=50)

    class Meta:
        model = Transaction
        fields = (
            "id",
            "amount",
            "transaction_date",
            "category",
            "category_name",
            "payment_way",
            "entry_type",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "entry_type", "created_at", "updated_at")

    def validate_payment_way(self, value: str) -> str:
        trimmed = value.strip()
        if trimmed in PaymentWay.values:
            return trimmed
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user is not None and UserPaymentWay.objects.filter(
            user=user, name=trimmed
        ).exists():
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

    def validate_category(self, category: UserCategory) -> UserCategory:
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not category.is_default and category.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                "Selected category is not available for your account."
            )
        return category

    def create(self, validated_data):
        user = self.context["request"].user
        validated_data["user"] = user
        validated_data["entry_type"] = self._resolve_entry_type(
            validated_data["payment_way"], user
        )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        payment_way = validated_data.get("payment_way", instance.payment_way)
        validated_data["entry_type"] = self._resolve_entry_type(
            payment_way, instance.user
        )
        return super().update(instance, validated_data)

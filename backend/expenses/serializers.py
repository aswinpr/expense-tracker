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


class TransactionSerializer(serializers.ModelSerializer):
    """Validates and serializes personal expense/inflow transactions with exact Decimal(12, 2)."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    payment_way = serializers.ChoiceField(choices=PaymentWay.choices)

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

    def validate_category(self, category: UserCategory) -> UserCategory:
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not category.is_default and category.user_id != getattr(user, "id", None):
            raise serializers.ValidationError(
                "Selected category is not available for your account."
            )
        return category

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        validated_data["entry_type"] = (
            EntryType.INCOME
            if validated_data["payment_way"] in INFLOW_PAYMENT_WAYS
            else EntryType.EXPENSE
        )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        payment_way = validated_data.get("payment_way", instance.payment_way)
        validated_data["entry_type"] = (
            EntryType.INCOME
            if payment_way in INFLOW_PAYMENT_WAYS
            else EntryType.EXPENSE
        )
        return super().update(instance, validated_data)

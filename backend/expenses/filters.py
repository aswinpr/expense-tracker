import django_filters
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q

from .models import EntryType, Transaction


def _parse_int_csv(value: str, field_label: str) -> list[int]:
    ids = []
    for raw in value.split(","):
        token = raw.strip()
        if not token:
            continue
        if not token.isdigit():
            raise ValidationError(f"Invalid {field_label} id: '{token}'.")
        ids.append(int(token))
    return ids


class TransactionFilterForm(forms.Form):
    def clean(self):
        cleaned = super().clean()
        start_date = cleaned.get("start_date")
        end_date = cleaned.get("end_date")
        if start_date and end_date and start_date > end_date:
            raise ValidationError("start_date cannot be after end_date.")
        min_amount = cleaned.get("min_amount")
        max_amount = cleaned.get("max_amount")
        if min_amount is not None and max_amount is not None and min_amount > max_amount:
            raise ValidationError("min_amount cannot be greater than max_amount.")
        return cleaned


class TransactionFilter(django_filters.FilterSet):
    """Multi-criteria filter aligned with composite index (user, transaction_date, payment_way, category)."""

    date = django_filters.DateFilter(field_name="transaction_date", lookup_expr="exact")
    start_date = django_filters.DateFilter(
        field_name="transaction_date", lookup_expr="gte"
    )
    end_date = django_filters.DateFilter(
        field_name="transaction_date", lookup_expr="lte"
    )
    month = django_filters.NumberFilter(
        field_name="transaction_date", lookup_expr="month"
    )
    year = django_filters.NumberFilter(
        field_name="transaction_date", lookup_expr="year"
    )
    payment_way = django_filters.CharFilter(
        field_name="payment_way", lookup_expr="exact"
    )
    payment_ways = django_filters.CharFilter(method="filter_payment_ways")
    accounts = django_filters.CharFilter(method="filter_accounts")
    category = django_filters.NumberFilter(field_name="category_id")
    categories = django_filters.CharFilter(method="filter_categories")
    entry_type = django_filters.CharFilter(method="filter_entry_type")
    min_amount = django_filters.NumberFilter(field_name="amount", lookup_expr="gte")
    max_amount = django_filters.NumberFilter(field_name="amount", lookup_expr="lte")
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = Transaction
        form = TransactionFilterForm
        fields = [
            "date",
            "start_date",
            "end_date",
            "month",
            "year",
            "payment_way",
            "payment_ways",
            "accounts",
            "category",
            "categories",
            "entry_type",
            "min_amount",
            "max_amount",
            "search",
        ]

    def filter_accounts(self, queryset, name, value):
        ids = _parse_int_csv(value, "account")
        if not ids:
            return queryset
        return queryset.filter(
            Q(account_id__in=ids)
            | Q(destination_account_id__in=ids)
            | Q(splits__account_id__in=ids)
        ).distinct()

    def filter_payment_ways(self, queryset, name, value):
        ways = [part.strip() for part in value.split(",") if part.strip()]
        if not ways:
            return queryset
        return queryset.filter(payment_way__in=ways)

    def filter_categories(self, queryset, name, value):
        ids = _parse_int_csv(value, "category")
        if not ids:
            return queryset
        return queryset.filter(category_id__in=ids)

    def filter_entry_type(self, queryset, name, value):
        val = (value or "").strip().lower()
        if not val or val == "all":
            return queryset
        if val == "emi":
            return queryset.filter(emi_plan__isnull=False)
        if val in (EntryType.EXPENSE, EntryType.INCOME, EntryType.TRANSFER):
            return queryset.filter(entry_type=val)
        return queryset

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(
            Q(notes__icontains=term)
            | Q(merchant_tag__icontains=term)
            | Q(category__name__icontains=term)
            | Q(payment_way__icontains=term)
        )

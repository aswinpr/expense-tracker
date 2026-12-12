import django_filters
from django import forms
from django.core.exceptions import ValidationError

from .models import PaymentWay, Transaction


class TransactionFilterForm(forms.Form):
    def clean(self):
        cleaned = super().clean()
        start_date = cleaned.get("start_date")
        end_date = cleaned.get("end_date")
        if start_date and end_date and start_date > end_date:
            raise ValidationError("start_date cannot be after end_date.")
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
    payment_way = django_filters.ChoiceFilter(
        field_name="payment_way", choices=PaymentWay.choices
    )
    category = django_filters.NumberFilter(field_name="category_id")
    search = django_filters.CharFilter(field_name="notes", lookup_expr="icontains")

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
            "category",
            "search",
        ]

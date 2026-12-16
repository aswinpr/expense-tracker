import calendar
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Count, DecimalField, Q, Sum
from django.db.models.functions import Coalesce, ExtractMonth, ExtractYear

from .models import (
    CREDIT_PAYMENT_WAYS,
    INFLOW_PAYMENT_WAYS,
    EntryType,
    UserPaymentWay,
)

ZERO = Decimal("0.00")
HUNDRED = Decimal("100.00")
DECIMAL_OUT = DecimalField(max_digits=12, decimal_places=2)

MONTH_ABBR = [
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]


def _fmt(val: Decimal | None) -> str:
    return f"{(val if val is not None else ZERO):.2f}"


def _compute_period_days(qs, query_params) -> int:
    if query_params.get("date"):
        return 1

    start_raw = query_params.get("start_date")
    end_raw = query_params.get("end_date")
    if start_raw and end_raw:
        try:
            d1 = date.fromisoformat(start_raw)
            d2 = date.fromisoformat(end_raw)
            return max((d2 - d1).days + 1, 1)
        except ValueError:
            pass

    year_raw = query_params.get("year")
    month_raw = query_params.get("month")
    if year_raw and month_raw:
        try:
            return calendar.monthrange(int(year_raw), int(month_raw))[1]
        except (ValueError, calendar.IllegalMonthError):
            pass

    if year_raw and not month_raw:
        try:
            yr = int(year_raw)
            return 366 if calendar.isleap(yr) else 365
        except ValueError:
            pass

    dates = list(qs.values_list("transaction_date", flat=True))
    if not dates:
        return 1
    return max((max(dates) - min(dates)).days + 1, 1)


def build_analytics_payload(qs, query_params, user=None) -> dict:
    qs = qs.exclude(entry_type=EntryType.TRANSFER)
    """Build single-response analytics payload using conditional SQL aggregations."""
    overall = qs.aggregate(
        total_inflows=Coalesce(
            Sum("amount", filter=Q(entry_type=EntryType.INCOME)),
            ZERO,
            output_field=DECIMAL_OUT,
        ),
        total_outflows=Coalesce(
            Sum("amount", filter=Q(entry_type=EntryType.EXPENSE)),
            ZERO,
            output_field=DECIMAL_OUT,
        ),
        credit_usage=Coalesce(
            Sum("amount", filter=Q(payment_way__in=CREDIT_PAYMENT_WAYS)),
            ZERO,
            output_field=DECIMAL_OUT,
        ),
    )

    total_inflows: Decimal = overall["total_inflows"] or ZERO
    total_outflows: Decimal = overall["total_outflows"] or ZERO
    net_savings = total_inflows - total_outflows
    credit_usage: Decimal = overall["credit_usage"] or ZERO

    period_days = _compute_period_days(qs, query_params)
    average_daily_spend = (total_outflows / Decimal(period_days)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    # Daily series (chronological ascending)
    daily_rows = list(
        qs.values("transaction_date")
        .annotate(
            outflows=Coalesce(
                Sum("amount", filter=Q(entry_type=EntryType.EXPENSE)),
                ZERO,
                output_field=DECIMAL_OUT,
            ),
            inflows=Coalesce(
                Sum("amount", filter=Q(entry_type=EntryType.INCOME)),
                ZERO,
                output_field=DECIMAL_OUT,
            ),
        )
        .order_by("transaction_date")
    )

    daily_series = [
        {
            "date": row["transaction_date"].isoformat(),
            "outflows": _fmt(row["outflows"]),
            "inflows": _fmt(row["inflows"]),
        }
        for row in daily_rows
    ]

    highest_day_row = max(
        (r for r in daily_rows if (r["outflows"] or ZERO) > ZERO),
        key=lambda r: r["outflows"],
        default=None,
    )
    highest_spending_day = (
        {
            "date": highest_day_row["transaction_date"].isoformat(),
            "amount": _fmt(highest_day_row["outflows"]),
        }
        if highest_day_row
        else None
    )

    # Monthly series (12-month padded when year is selected without month)
    monthly_rows = list(
        qs.annotate(
            year=ExtractYear("transaction_date"),
            month=ExtractMonth("transaction_date"),
        )
        .values("year", "month")
        .annotate(
            expenses=Coalesce(
                Sum("amount", filter=Q(entry_type=EntryType.EXPENSE)),
                ZERO,
                output_field=DECIMAL_OUT,
            ),
            inflows=Coalesce(
                Sum("amount", filter=Q(entry_type=EntryType.INCOME)),
                ZERO,
                output_field=DECIMAL_OUT,
            ),
        )
        .order_by("year", "month")
    )
    monthly_map = {
        (row["year"], row["month"]): row
        for row in monthly_rows
        if row["year"] is not None and row["month"] is not None
    }

    year_param = query_params.get("year")
    month_param = query_params.get("month")
    monthly_series = []
    if year_param and not month_param:
        yr = int(year_param)
        for m in range(1, 13):
            row = monthly_map.get((yr, m))
            exp = row["expenses"] if row else ZERO
            inc = row["inflows"] if row else ZERO
            monthly_series.append(
                {
                    "year": yr,
                    "month": m,
                    "label": f"{MONTH_ABBR[m]} {yr}",
                    "expenses": _fmt(exp),
                    "inflows": _fmt(inc),
                    "net": _fmt(inc - exp),
                }
            )
    else:
        for (yr, m), row in sorted(monthly_map.items()):
            exp = row["expenses"] or ZERO
            inc = row["inflows"] or ZERO
            monthly_series.append(
                {
                    "year": yr,
                    "month": m,
                    "label": f"{MONTH_ABBR[m]} {yr}",
                    "expenses": _fmt(exp),
                    "inflows": _fmt(inc),
                    "net": _fmt(inc - exp),
                }
            )

    # Category breakdown (outflows only)
    cat_rows = list(
        qs.filter(entry_type=EntryType.EXPENSE)
        .values("category_id", "category__name")
        .annotate(
            amount=Coalesce(Sum("amount"), ZERO, output_field=DECIMAL_OUT),
            count=Count("id"),
        )
        .order_by("-amount", "category__name")
    )

    category_breakdown = []
    for row in cat_rows:
        amt = row["amount"] or ZERO
        pct = (
            ((amt / total_outflows) * HUNDRED).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            if total_outflows > ZERO
            else ZERO
        )
        category_breakdown.append(
            {
                "category_id": row["category_id"],
                "category_name": row["category__name"],
                "amount": _fmt(amt),
                "percentage": _fmt(pct),
                "count": row["count"],
            }
        )

    top_category = (
        {
            "id": category_breakdown[0]["category_id"],
            "name": category_breakdown[0]["category_name"],
            "amount": category_breakdown[0]["amount"],
        }
        if category_breakdown
        else None
    )

    # Payment way breakdown
    pay_rows = list(
        qs.values("payment_way")
        .annotate(
            amount=Coalesce(Sum("amount"), ZERO, output_field=DECIMAL_OUT),
            count=Count("id"),
        )
        .order_by("-amount", "payment_way")
    )

    custom_inflow_ways = set()
    if user is not None and user.is_authenticated:
        custom_inflow_ways = set(
            UserPaymentWay.objects.filter(
                user=user, default_entry_type=EntryType.INCOME
            ).values_list("name", flat=True)
        )

    payment_way_breakdown = [
        {
            "payment_way": row["payment_way"],
            "amount": _fmt(row["amount"]),
            "count": row["count"],
            "is_credit": row["payment_way"] in CREDIT_PAYMENT_WAYS,
            "is_inflow": (
                row["payment_way"] in INFLOW_PAYMENT_WAYS
                or row["payment_way"] in custom_inflow_ways
            ),
        }
        for row in pay_rows
    ]

    most_used_row = max(
        pay_rows,
        key=lambda r: (r["count"], r["amount"] or ZERO),
        default=None,
    )
    most_used_payment_way = (
        {
            "payment_way": most_used_row["payment_way"],
            "count": most_used_row["count"],
            "amount": _fmt(most_used_row["amount"]),
        }
        if most_used_row
        else None
    )

    return {
        "kpi_summary": {
            "total_inflows": _fmt(total_inflows),
            "total_outflows": _fmt(total_outflows),
            "net_savings": _fmt(net_savings),
            "credit_usage": _fmt(credit_usage),
            "average_daily_spend": _fmt(average_daily_spend),
            "highest_spending_day": highest_spending_day,
            "top_category": top_category,
            "most_used_payment_way": most_used_payment_way,
        },
        "daily_series": daily_series,
        "monthly_series": monthly_series,
        "category_breakdown": category_breakdown,
        "payment_way_breakdown": payment_way_breakdown,
    }

import calendar
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

ZERO = Decimal("0.00")
TWO_PLACES = Decimal("0.01")


def _q(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def add_months(base_date: date, months: int) -> date:
    """Advance base_date by `months`, clamping day to the target month's last day."""
    month_index = base_date.month - 1 + months
    year = base_date.year + month_index // 12
    month = month_index % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(base_date.day, last_day))


def generate_emi_schedule(
    *,
    principal_amount: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
    start_date: date,
    processing_fee: Decimal = ZERO,
    flat_monthly_emi: Decimal | None = None,
) -> tuple[Decimal, list[dict]]:
    """Compute monthly EMI and exact Decimal installment schedule."""
    principal = _q(principal_amount)
    rate = _q(annual_interest_rate)
    fee = _q(processing_fee)

    rows: list[dict] = []

    if flat_monthly_emi is not None:
        monthly_emi = _q(flat_monthly_emi)
        base_principal = _q(principal / Decimal(tenure_months))
        allocated_principal = ZERO
        for idx in range(1, tenure_months + 1):
            if idx < tenure_months:
                p_comp = base_principal
                allocated_principal += p_comp
            else:
                p_comp = principal - allocated_principal
            i_comp = max(ZERO, monthly_emi - p_comp)
            f_comp = fee if idx == 1 else ZERO
            rows.append(
                {
                    "installment_number": idx,
                    "due_date": add_months(start_date, idx - 1),
                    "principal_component": p_comp,
                    "interest_component": i_comp,
                    "fee_component": f_comp,
                    "total_amount": p_comp + i_comp + f_comp,
                }
            )
        return monthly_emi, rows

    if rate == ZERO:
        base_principal = _q(principal / Decimal(tenure_months))
        allocated_principal = ZERO
        for idx in range(1, tenure_months + 1):
            if idx < tenure_months:
                p_comp = base_principal
                allocated_principal += p_comp
            else:
                p_comp = principal - allocated_principal
            f_comp = fee if idx == 1 else ZERO
            rows.append(
                {
                    "installment_number": idx,
                    "due_date": add_months(start_date, idx - 1),
                    "principal_component": p_comp,
                    "interest_component": ZERO,
                    "fee_component": f_comp,
                    "total_amount": p_comp + f_comp,
                }
            )
        return base_principal, rows

    monthly_rate = rate / Decimal("1200")
    factor = (Decimal("1") + monthly_rate) ** tenure_months
    monthly_emi = _q(principal * monthly_rate * factor / (factor - Decimal("1")))

    remaining = principal
    for idx in range(1, tenure_months + 1):
        i_comp = _q(remaining * monthly_rate)
        if idx < tenure_months:
            p_comp = min(remaining, monthly_emi - i_comp)
            remaining -= p_comp
        else:
            p_comp = remaining
            remaining = ZERO
        f_comp = fee if idx == 1 else ZERO
        rows.append(
            {
                "installment_number": idx,
                "due_date": add_months(start_date, idx - 1),
                "principal_component": p_comp,
                "interest_component": i_comp,
                "fee_component": f_comp,
                "total_amount": p_comp + i_comp + f_comp,
            }
        )

    return monthly_emi, rows

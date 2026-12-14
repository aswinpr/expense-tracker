import csv
from decimal import Decimal

from django.contrib.auth import authenticate
from django.db.models import Count, DecimalField, OuterRef, ProtectedError, Q, Subquery, Sum
from django.db.models.functions import Coalesce, ExtractMonth, ExtractYear
from django.http import HttpResponse
from rest_framework import generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from .analytics import build_analytics_payload
from .filters import TransactionFilter
from .models import (
    CREDIT_ACCOUNT_CATEGORIES,
    CREDIT_PAYMENT_WAYS,
    DEFAULT_PAYMENT_WAYS,
    INFLOW_PAYMENT_WAYS,
    BillRepayment,
    EntryType,
    PaymentAccount,
    Transaction,
    UserCategory,
    UserPaymentWay,
    ensure_default_accounts_for_user,
)
from .serializers import (
    BillRepaymentSerializer,
    PaymentAccountSerializer,
    RegisterSerializer,
    TransactionSerializer,
    UserCategorySerializer,
    UserPaymentWaySerializer,
    UserSerializer,
)

ZERO = Decimal("0.00")
DECIMAL_OUT = DecimalField(max_digits=12, decimal_places=2)


def _fmt_dec(val: Decimal | None) -> str:
    return f"{(val if val is not None else ZERO):.2f}"


def _summary_annotations():
    return {
        "inflows": Coalesce(
            Sum("amount", filter=Q(entry_type=EntryType.INCOME)),
            ZERO,
            output_field=DECIMAL_OUT,
        ),
        "outflows": Coalesce(
            Sum("amount", filter=Q(entry_type=EntryType.EXPENSE)),
            ZERO,
            output_field=DECIMAL_OUT,
        ),
        "credit_usage": Coalesce(
            Sum("amount", filter=Q(payment_way__in=CREDIT_PAYMENT_WAYS)),
            ZERO,
            output_field=DECIMAL_OUT,
        ),
        "count": Count("id"),
    }


class HealthView(APIView):
    """Unauthenticated healthcheck endpoint for container readiness."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"status": "ok"}, status=status.HTTP_200_OK)


class RegisterView(generics.CreateAPIView):
    """Registers a new user and returns JWT access/refresh tokens."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Authenticates user credentials and returns JWT access/refresh tokens."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        username = (request.data.get("username") or "").strip()
        password = request.data.get("password") or ""
        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_200_OK,
        )


class RefreshView(TokenRefreshView):
    """Refreshes an expired JWT access token."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []


class MeView(APIView):
    """Returns the currently authenticated user's profile."""

    def get(self, request):
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)


class CategoryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Lists default + user custom categories, creates custom categories, and deletes unused ones."""

    serializer_class = UserCategorySerializer
    pagination_class = None

    def get_queryset(self):
        return UserCategory.objects.filter(
            Q(user__isnull=True) | Q(user=self.request.user)
        ).order_by("-is_default", "name")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.is_default or instance.user_id != request.user.id:
            return Response(
                {"detail": "Default categories cannot be deleted."},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {
                    "detail": "Cannot delete category because it is used by existing transactions."
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class PaymentWayView(APIView):
    """Lists selectable Payment Ways (7 defaults + user customs) and filter options (+ historical)."""

    def get(self, request):
        defaults = [
            {
                "id": None,
                "name": way,
                "default_entry_type": (
                    EntryType.INCOME if way in INFLOW_PAYMENT_WAYS else EntryType.EXPENSE
                ),
                "is_default": True,
            }
            for way in DEFAULT_PAYMENT_WAYS
        ]
        customs = UserPaymentWaySerializer(
            UserPaymentWay.objects.filter(user=request.user).order_by("name"),
            many=True,
        ).data
        ensure_default_accounts_for_user(request.user)
        custom_accounts = PaymentAccount.objects.filter(
            user=request.user, is_default=False
        ).order_by("name")
        existing_names = {item["name"].lower() for item in defaults + list(customs)}
        account_options = [
            {
                "id": acc.id,
                "name": acc.name,
                "default_entry_type": EntryType.EXPENSE,
                "is_default": False,
            }
            for acc in custom_accounts
            if acc.name.lower() not in existing_names
        ]
        selectable_options = defaults + list(customs) + account_options

        selectable_names = [item["name"] for item in selectable_options]
        seen = set(selectable_names)
        historical_names = sorted(
            way
            for way in Transaction.objects.filter(user=request.user)
            .values_list("payment_way", flat=True)
            .distinct()
            if way and way not in seen
        )
        filter_options = selectable_names + historical_names

        return Response(
            {
                "selectable_options": selectable_options,
                "filter_options": filter_options,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = UserPaymentWaySerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


def _annotated_accounts_queryset(user):
    inflows_sq = (
        Transaction.objects.filter(
            account_id=OuterRef("pk"), entry_type=EntryType.INCOME
        )
        .values("account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    outflows_sq = (
        Transaction.objects.filter(
            account_id=OuterRef("pk"), entry_type=EntryType.EXPENSE
        )
        .values("account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    repay_paid_sq = (
        BillRepayment.objects.filter(source_account_id=OuterRef("pk"))
        .values("source_account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    repay_recv_sq = (
        BillRepayment.objects.filter(credit_account_id=OuterRef("pk"))
        .values("credit_account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    return (
        PaymentAccount.objects.filter(user=user)
        .annotate(
            agg_inflows=Coalesce(Subquery(inflows_sq, output_field=DECIMAL_OUT), ZERO),
            agg_outflows=Coalesce(Subquery(outflows_sq, output_field=DECIMAL_OUT), ZERO),
            agg_repayments_paid=Coalesce(
                Subquery(repay_paid_sq, output_field=DECIMAL_OUT), ZERO
            ),
            agg_repayments_received=Coalesce(
                Subquery(repay_recv_sq, output_field=DECIMAL_OUT), ZERO
            ),
        )
        .order_by("-is_default", "id")
    )


class PaymentAccountListCreateView(APIView):
    """Lists user PaymentAccounts with live PostgreSQL aggregations and creates custom accounts."""

    def get(self, request):
        ensure_default_accounts_for_user(request.user)
        accounts = list(_annotated_accounts_queryset(request.user))
        serialized = PaymentAccountSerializer(
            accounts, many=True, context={"request": request}
        ).data

        total_liquid = ZERO
        total_credit_dues = ZERO
        for acc_data in serialized:
            if acc_data["is_credit"]:
                used = Decimal(acc_data["used_amount"] or "0.00")
                if used > ZERO:
                    total_credit_dues += used
            else:
                total_liquid += Decimal(acc_data["current_balance"] or "0.00")

        return Response(
            {
                "accounts": serialized,
                "summary": {
                    "total_liquid_cash": _fmt_dec(total_liquid),
                    "total_credit_dues": _fmt_dec(total_credit_dues),
                },
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        ensure_default_accounts_for_user(request.user)
        serializer = PaymentAccountSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        account = serializer.save(user=request.user, is_default=False)
        annotated = _annotated_accounts_queryset(request.user).get(pk=account.pk)
        return Response(
            PaymentAccountSerializer(annotated, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class PaymentAccountDetailView(APIView):
    """Updates opening_balance or credit_limit on a user-owned PaymentAccount."""

    def patch(self, request, pk):
        try:
            account = PaymentAccount.objects.get(pk=pk, user=request.user)
        except PaymentAccount.DoesNotExist:
            return Response(
                {"detail": "Account not found."}, status=status.HTTP_404_NOT_FOUND
            )
        serializer = PaymentAccountSerializer(
            account, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        annotated = _annotated_accounts_queryset(request.user).get(pk=account.pk)
        return Response(
            PaymentAccountSerializer(annotated, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class BillRepaymentCreateView(APIView):
    """Records a bill repayment toward a credit card or pay-later account."""

    def post(self, request, pk):
        try:
            credit_account = PaymentAccount.objects.get(pk=pk, user=request.user)
        except PaymentAccount.DoesNotExist:
            return Response(
                {"detail": "Account not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if credit_account.account_category not in CREDIT_ACCOUNT_CATEGORIES:
            return Response(
                {"detail": "Bill repayments can only target Credit Card or Pay Later accounts."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = BillRepaymentSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        repayment = serializer.save(user=request.user, credit_account=credit_account)
        return Response(
            BillRepaymentSerializer(repayment, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class TransactionViewSet(viewsets.ModelViewSet):
    """CRUD, multi-filter, summary aggregation, and CSV export viewset for user transactions."""

    serializer_class = TransactionSerializer
    filterset_class = TransactionFilter

    def get_queryset(self):
        return (
            Transaction.objects.filter(user=self.request.user)
            .select_related("category")
            .order_by("-transaction_date", "-created_at")
        )

    def _get_filtered_queryset(self):
        filterset = self.filterset_class(
            self.request.query_params,
            queryset=self.get_queryset(),
            request=self.request,
        )
        if not filterset.is_valid():
            raise DRFValidationError(filterset.errors)
        return filterset.qs

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        qs = self._get_filtered_queryset()
        ann = _summary_annotations()

        overall = qs.aggregate(**ann)
        total_inflows = overall["inflows"] or ZERO
        total_outflows = overall["outflows"] or ZERO
        net_balance = total_inflows - total_outflows
        credit_usage = overall["credit_usage"] or ZERO

        daily_rows = (
            qs.values("transaction_date")
            .annotate(**ann)
            .order_by("-transaction_date")
        )
        monthly_rows = (
            qs.annotate(
                year=ExtractYear("transaction_date"),
                month=ExtractMonth("transaction_date"),
            )
            .values("year", "month")
            .annotate(**ann)
            .order_by("-year", "-month")
        )
        yearly_rows = (
            qs.annotate(year=ExtractYear("transaction_date"))
            .values("year")
            .annotate(**ann)
            .order_by("-year")
        )

        return Response(
            {
                "total_inflows": _fmt_dec(total_inflows),
                "total_outflows": _fmt_dec(total_outflows),
                "net_balance": _fmt_dec(net_balance),
                "credit_usage": _fmt_dec(credit_usage),
                "daily_totals": [
                    {
                        "date": row["transaction_date"].isoformat(),
                        "inflows": _fmt_dec(row["inflows"]),
                        "outflows": _fmt_dec(row["outflows"]),
                        "net": _fmt_dec((row["inflows"] or ZERO) - (row["outflows"] or ZERO)),
                        "credit_usage": _fmt_dec(row["credit_usage"]),
                        "count": row["count"],
                    }
                    for row in daily_rows
                ],
                "monthly_totals": [
                    {
                        "year": row["year"],
                        "month": row["month"],
                        "inflows": _fmt_dec(row["inflows"]),
                        "outflows": _fmt_dec(row["outflows"]),
                        "net": _fmt_dec((row["inflows"] or ZERO) - (row["outflows"] or ZERO)),
                        "credit_usage": _fmt_dec(row["credit_usage"]),
                        "count": row["count"],
                    }
                    for row in monthly_rows
                ],
                "yearly_totals": [
                    {
                        "year": row["year"],
                        "inflows": _fmt_dec(row["inflows"]),
                        "outflows": _fmt_dec(row["outflows"]),
                        "net": _fmt_dec((row["inflows"] or ZERO) - (row["outflows"] or ZERO)),
                        "credit_usage": _fmt_dec(row["credit_usage"]),
                        "count": row["count"],
                    }
                    for row in yearly_rows
                ],
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="analytics")
    def analytics(self, request):
        qs = self._get_filtered_queryset()
        return Response(
            build_analytics_payload(qs, request.query_params, user=request.user),
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="export")
    def export(self, request):
        qs = self._get_filtered_queryset()
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="expenses_export.csv"'

        writer = csv.writer(response)
        writer.writerow(
            ["Date", "Amount (INR)", "For What", "Payment Way", "Flow Type", "Note"]
        )
        for tx in qs:
            flow_label = "Inflow" if tx.entry_type == EntryType.INCOME else "Outflow"
            writer.writerow(
                [
                    tx.transaction_date.isoformat(),
                    _fmt_dec(tx.amount),
                    tx.category.name,
                    tx.payment_way,
                    flow_label,
                    tx.notes,
                ]
            )
        return response

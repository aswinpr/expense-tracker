import csv
from decimal import Decimal

from django.contrib.auth import authenticate
from django.db.models import Count, DecimalField, ProtectedError, Q, Sum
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
    CREDIT_PAYMENT_WAYS,
    INFLOW_PAYMENT_WAYS,
    EntryType,
    PaymentWay,
    Transaction,
    UserCategory,
    UserPaymentWay,
)
from .serializers import (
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
    """Lists 11 built-in Payment Ways merged with user's custom options, and creates custom ones."""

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
            for way in PaymentWay.values
        ]
        customs = UserPaymentWaySerializer(
            UserPaymentWay.objects.filter(user=request.user).order_by("name"),
            many=True,
        ).data
        return Response(defaults + list(customs), status=status.HTTP_200_OK)

    def post(self, request):
        serializer = UserPaymentWaySerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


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

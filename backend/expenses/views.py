import csv
from decimal import Decimal

from django.contrib.auth import authenticate
from django.db import connection
from django.db import transaction as db_transaction
from django.db.models import Count, DecimalField, OuterRef, ProtectedError, Q, Subquery, Sum
from django.db.models.functions import Coalesce, ExtractMonth, ExtractYear
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from .analytics import build_analytics_payload
from .emi import generate_emi_schedule
from .filters import TransactionFilter
from .importer import commit_workbook_import, parse_statement_workbook
from .models import (
    CREDIT_ACCOUNT_CATEGORIES,
    CREDIT_PAYMENT_WAYS,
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
    ensure_default_accounts_for_user,
    resolve_account_for_payment_way,
)
from .serializers import (
    BillRepaymentSerializer,
    BulkDeleteSerializer,
    BulkUpdateSerializer,
    CashReconcileSerializer,
    ConvertToEMISerializer,
    CreateEMISerializer,
    EMIPlanSerializer,
    MerchantTagRuleSerializer,
    PayInstallmentSerializer,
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
        try:
            connection.ensure_connection()
        except Exception:
            return Response(
                {"status": "error", "database": "unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({"status": "ok", "database": "ok"}, status=status.HTTP_200_OK)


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
            account_id=OuterRef("pk"),
            entry_type=EntryType.EXPENSE,
            emi_plan__isnull=True,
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
    emi_principal_sq = (
        EMIInstallment.objects.filter(
            emi_plan__account_id=OuterRef("pk"),
            emi_plan__status=EMIStatus.ACTIVE,
            is_paid=False,
        )
        .values("emi_plan__account_id")
        .annotate(total=Sum("principal_component"))
        .values("total")[:1]
    )
    emi_principal_paid_sq = (
        EMIInstallment.objects.filter(
            paid_from_account_id=OuterRef("pk"),
            is_paid=True,
        )
        .values("paid_from_account_id")
        .annotate(total=Sum("principal_component"))
        .values("total")[:1]
    )
    splits_out_sq = (
        TransactionSplit.objects.filter(
            account_id=OuterRef("pk"),
            transaction__entry_type=EntryType.EXPENSE,
            transaction__emi_plan__isnull=True,
        )
        .values("account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    splits_in_sq = (
        TransactionSplit.objects.filter(
            account_id=OuterRef("pk"),
            transaction__entry_type=EntryType.INCOME,
        )
        .values("account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    transfers_out_sq = (
        Transaction.objects.filter(
            account_id=OuterRef("pk"),
            entry_type=EntryType.TRANSFER,
        )
        .values("account_id")
        .annotate(total=Sum("amount"))
        .values("total")[:1]
    )
    transfers_in_sq = (
        Transaction.objects.filter(
            destination_account_id=OuterRef("pk"),
            entry_type=EntryType.TRANSFER,
        )
        .values("destination_account_id")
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
            agg_emi_principal=Coalesce(
                Subquery(emi_principal_sq, output_field=DECIMAL_OUT), ZERO
            ),
            agg_emi_principal_paid=Coalesce(
                Subquery(emi_principal_paid_sq, output_field=DECIMAL_OUT), ZERO
            ),
            agg_splits_out=Coalesce(
                Subquery(splits_out_sq, output_field=DECIMAL_OUT), ZERO
            ),
            agg_splits_in=Coalesce(
                Subquery(splits_in_sq, output_field=DECIMAL_OUT), ZERO
            ),
            agg_transfers_out=Coalesce(
                Subquery(transfers_out_sq, output_field=DECIMAL_OUT), ZERO
            ),
            agg_transfers_in=Coalesce(
                Subquery(transfers_in_sq, output_field=DECIMAL_OUT), ZERO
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


class CashReconcileView(APIView):
    """Computes physical cash variance and optionally logs a Cash Adjustment / Misc transaction."""

    def post(self, request, pk):
        try:
            account = _annotated_accounts_queryset(request.user).get(pk=pk)
        except PaymentAccount.DoesNotExist:
            return Response(
                {"detail": "Account not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if account.account_category != AccountCategory.CASH:
            return Response(
                {"detail": "Cash reconciliation is only available for Cash accounts."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CashReconcileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        serialized_acc = PaymentAccountSerializer(
            account, context={"request": request}
        ).data
        app_balance = Decimal(serialized_acc["current_balance"])
        actual_balance = data["actual_balance"]
        difference = actual_balance - app_balance

        adjustment_type = "none"
        adjustment_amount = ZERO
        if difference < ZERO:
            adjustment_type = EntryType.EXPENSE
            adjustment_amount = abs(difference)
        elif difference > ZERO:
            adjustment_type = EntryType.INCOME
            adjustment_amount = difference

        created_tx_id = None
        new_balance = app_balance

        if data.get("create_adjustment", True) and difference != ZERO:
            tx_date = data.get("transaction_date") or timezone.localdate()
            notes = (data.get("notes") or "").strip() or "Cash reconciliation adjustment"
            with db_transaction.atomic():
                category = UserCategory.objects.filter(
                    Q(user=request.user) | Q(user__isnull=True, is_default=True),
                    name__iexact="Cash Adjustment / Misc",
                ).first()
                if category is None:
                    category = UserCategory.objects.create(
                        user=request.user,
                        name="Cash Adjustment / Misc",
                        is_default=False,
                    )
                tx = Transaction.objects.create(
                    user=request.user,
                    entry_type=adjustment_type,
                    transaction_date=tx_date,
                    amount=adjustment_amount,
                    category=category,
                    payment_way=account.name,
                    account=account,
                    notes=notes,
                )
                created_tx_id = tx.id
            refreshed = _annotated_accounts_queryset(request.user).get(pk=pk)
            new_balance = Decimal(
                PaymentAccountSerializer(refreshed, context={"request": request}).data[
                    "current_balance"
                ]
            )

        return Response(
            {
                "account_id": account.id,
                "account_name": account.name,
                "app_balance": _fmt_dec(app_balance),
                "actual_balance": _fmt_dec(actual_balance),
                "difference": _fmt_dec(difference),
                "adjustment_type": adjustment_type,
                "adjustment_amount": _fmt_dec(adjustment_amount),
                "transaction_id": created_tx_id,
                "new_balance": _fmt_dec(new_balance),
            },
            status=status.HTTP_200_OK,
        )


class TransactionViewSet(viewsets.ModelViewSet):
    """CRUD, multi-filter, summary aggregation, and CSV export viewset for user transactions."""

    serializer_class = TransactionSerializer
    filterset_class = TransactionFilter

    def get_queryset(self):
        return (
            Transaction.objects.filter(user=self.request.user)
            .select_related("category", "destination_account", "emi_plan")
            .prefetch_related("splits", "splits__account")
            .order_by("-transaction_date", "-created_at")
        )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        overall = queryset.aggregate(**_summary_annotations())
        inflows = overall["inflows"] or ZERO
        outflows = overall["outflows"] or ZERO
        filtered_totals = {
            "count": overall["count"] or 0,
            "total_inflows": _fmt_dec(inflows),
            "total_outflows": _fmt_dec(outflows),
            "net_balance": _fmt_dec(inflows - outflows),
        }

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response = self.get_paginated_response(serializer.data)
            response.data["filtered_totals"] = filtered_totals
            return response

        serializer = self.get_serializer(queryset, many=True)
        return Response(
            {
                "count": len(serializer.data),
                "filtered_totals": filtered_totals,
                "results": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def _resolve_bulk_queryset(self, request, transaction_ids, apply_to_filtered, filters):
        base_qs = self.get_queryset()
        if apply_to_filtered:
            filterset = self.filterset_class(
                filters or {},
                queryset=base_qs,
                request=request,
            )
            if not filterset.is_valid():
                raise DRFValidationError(filterset.errors)
            return filterset.qs
        return base_qs.filter(id__in=transaction_ids or [])

    @action(detail=False, methods=["post"], url_path="bulk-update")
    def bulk_update(self, request):
        serializer = BulkUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if not data.get("apply_to_filtered") and not data.get("transaction_ids"):
            return Response(
                {"detail": "Select at least one transaction or apply_to_filtered."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        category = None
        if data.get("category_id") is not None:
            category = UserCategory.objects.filter(pk=data["category_id"]).first()
            if category is None or (
                not category.is_default and category.user_id != request.user.id
            ):
                return Response(
                    {"detail": "Selected category is not available."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        account = None
        if data.get("account_id") is not None:
            account = PaymentAccount.objects.filter(
                pk=data["account_id"], user=request.user
            ).first()
            if account is None:
                return Response(
                    {"detail": "Selected account is not available."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        qs = self._resolve_bulk_queryset(
            request,
            data.get("transaction_ids"),
            data.get("apply_to_filtered"),
            data.get("filters"),
        )

        merchant_tag = data.get("merchant_tag")
        note_mode = data.get("note_mode", "")
        note_text = (data.get("note_text") or "").strip()

        updated_count = 0
        with db_transaction.atomic():
            for tx in qs:
                changed = False
                if category is not None and tx.entry_type != EntryType.TRANSFER:
                    tx.category = category
                    changed = True
                if merchant_tag is not None:
                    tx.merchant_tag = merchant_tag.strip() or None
                    changed = True
                if (
                    account is not None
                    and tx.entry_type != EntryType.TRANSFER
                    and not tx.splits.exists()
                ):
                    tx.account = account
                    tx.payment_way = account.name
                    changed = True
                if note_mode == "replace":
                    tx.notes = note_text
                    changed = True
                elif note_mode == "append" and note_text:
                    tx.notes = f"{tx.notes} | {note_text}" if tx.notes else note_text
                    changed = True
                if changed:
                    tx.save()
                    updated_count += 1

            rule_saved = False
            kw = (data.get("save_rule_keyword") or "").strip()
            if kw:
                MerchantTagRule.objects.update_or_create(
                    user=request.user,
                    keyword=kw,
                    defaults={
                        "clean_merchant_name": (merchant_tag or "").strip(),
                        "category": category,
                        "default_account": account,
                        "is_active": True,
                    },
                )
                rule_saved = True

        return Response(
            {"updated_count": updated_count, "rule_saved": rule_saved},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"], url_path="bulk-delete")
    def bulk_delete(self, request):
        serializer = BulkDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if not data.get("apply_to_filtered") and not data.get("transaction_ids"):
            return Response(
                {"detail": "Select at least one transaction or apply_to_filtered."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        qs = self._resolve_bulk_queryset(
            request,
            data.get("transaction_ids"),
            data.get("apply_to_filtered"),
            data.get("filters"),
        )
        with db_transaction.atomic():
            deleted_count, _ = qs.delete()

        return Response({"deleted_count": deleted_count}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="convert-to-emi")
    def convert_to_emi(self, request, pk=None):
        tx = self.get_object()
        if hasattr(tx, "emi_plan"):
            return Response(
                {"detail": "This transaction has already been converted to EMI."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if tx.entry_type != EntryType.EXPENSE:
            return Response(
                {"detail": "Only expense transactions can be converted to EMI."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ensure_default_accounts_for_user(request.user)
        account = tx.account or resolve_account_for_payment_way(
            request.user.id, tx.payment_way
        )
        if account is None or account.account_category not in CREDIT_ACCOUNT_CATEGORIES:
            return Response(
                {"detail": "Only Credit Card or Pay Later transactions can be converted to EMI."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ConvertToEMISerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        start_date = data.get("start_date") or tx.transaction_date
        monthly_emi, schedule = generate_emi_schedule(
            principal_amount=tx.amount,
            annual_interest_rate=data["interest_rate"],
            tenure_months=data["tenure_months"],
            start_date=start_date,
            processing_fee=data["processing_fee"],
            flat_monthly_emi=data.get("flat_monthly_emi"),
        )

        with db_transaction.atomic():
            if tx.account_id != account.id:
                tx.account = account
                tx.save(update_fields=["account"])
            plan = EMIPlan.objects.create(
                user=request.user,
                account=account,
                source_transaction=tx,
                title=data.get("title") or tx.notes or tx.category.name,
                notes=data.get("notes") or tx.notes,
                principal_amount=tx.amount,
                interest_rate=data["interest_rate"],
                processing_fee=data["processing_fee"],
                tenure_months=data["tenure_months"],
                monthly_emi=monthly_emi,
                start_date=start_date,
                status=EMIStatus.ACTIVE,
            )
            EMIInstallment.objects.bulk_create(
                [EMIInstallment(emi_plan=plan, **row) for row in schedule]
            )

        plan = EMIPlan.objects.prefetch_related("installments").get(pk=plan.pk)
        return Response(EMIPlanSerializer(plan).data, status=status.HTTP_201_CREATED)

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
            if tx.entry_type == EntryType.INCOME:
                flow_label = "Inflow"
            elif tx.entry_type == EntryType.TRANSFER:
                flow_label = "Transfer"
            else:
                flow_label = "Outflow"
            writer.writerow(
                [
                    tx.transaction_date.isoformat(),
                    _fmt_dec(tx.amount),
                    tx.category.name if tx.category else "Transfer",
                    tx.payment_way,
                    flow_label,
                    tx.notes,
                ]
            )
        return response


class EMIListCreateView(APIView):
    """Lists user EMI plans with schedules, and creates a new Credit/Pay-Later purchase + EMI plan."""

    def get(self, request):
        plans = (
            EMIPlan.objects.filter(user=request.user)
            .select_related("account")
            .prefetch_related("installments", "installments__paid_from_account")
            .order_by("-created_at")
        )
        return Response(EMIPlanSerializer(plans, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        ensure_default_accounts_for_user(request.user)
        serializer = CreateEMISerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        account = data["account"]
        principal = data["principal_amount"]
        monthly_emi, schedule = generate_emi_schedule(
            principal_amount=principal,
            annual_interest_rate=data["interest_rate"],
            tenure_months=data["tenure_months"],
            start_date=data["start_date"],
            processing_fee=data["processing_fee"],
            flat_monthly_emi=data.get("flat_monthly_emi"),
        )

        with db_transaction.atomic():
            tx = Transaction.objects.create(
                user=request.user,
                amount=principal,
                transaction_date=data["transaction_date"],
                category=data["category"],
                payment_way=account.name,
                account=account,
                entry_type=EntryType.EXPENSE,
                notes=data.get("notes") or data.get("title") or "",
            )
            plan = EMIPlan.objects.create(
                user=request.user,
                account=account,
                source_transaction=tx,
                title=data.get("title") or tx.notes or data["category"].name,
                notes=data.get("notes") or "",
                principal_amount=principal,
                interest_rate=data["interest_rate"],
                processing_fee=data["processing_fee"],
                tenure_months=data["tenure_months"],
                monthly_emi=monthly_emi,
                start_date=data["start_date"],
                status=EMIStatus.ACTIVE,
            )
            EMIInstallment.objects.bulk_create(
                [EMIInstallment(emi_plan=plan, **row) for row in schedule]
            )

        plan = EMIPlan.objects.prefetch_related("installments").get(pk=plan.pk)
        return Response(EMIPlanSerializer(plan).data, status=status.HTTP_201_CREATED)


class EMIPayInstallmentView(APIView):
    """Marks an upcoming EMI installment as paid, restoring credit limit and deducting bank balance."""

    def post(self, request, pk):
        try:
            plan = EMIPlan.objects.prefetch_related("installments").get(
                pk=pk, user=request.user
            )
        except EMIPlan.DoesNotExist:
            return Response(
                {"detail": "EMI plan not found."}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = PayInstallmentSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        installment_id = data.get("installment_id")
        if installment_id is not None:
            installment = plan.installments.filter(pk=installment_id).first()
            if installment is None:
                return Response(
                    {"detail": "Installment not found for this EMI plan."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if installment.is_paid:
                return Response(
                    {"detail": "This installment is already paid."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            installment = (
                plan.installments.filter(is_paid=False)
                .order_by("installment_number")
                .first()
            )
            if installment is None:
                return Response(
                    {"detail": "All installments for this EMI plan are already paid."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        paid_from = data.get("paid_from_account")
        paid_date = data["paid_date"]

        with db_transaction.atomic():
            interest_and_fee = installment.interest_component + installment.fee_component
            payment_tx = None
            if paid_from is not None and interest_and_fee > ZERO:
                cat = (
                    plan.source_transaction.category
                    if plan.source_transaction is not None
                    else UserCategory.objects.filter(is_default=True).first()
                )
                if cat is not None:
                    payment_tx = Transaction.objects.create(
                        user=request.user,
                        amount=interest_and_fee,
                        transaction_date=paid_date,
                        category=cat,
                        payment_way=paid_from.name,
                        account=paid_from,
                        entry_type=EntryType.EXPENSE,
                        notes=f"EMI Interest/Fee ({installment.installment_number}/{plan.tenure_months}): {plan.title}",
                    )

            installment.is_paid = True
            installment.paid_date = paid_date
            installment.paid_from_account = paid_from
            installment.payment_transaction = payment_tx
            installment.save()

            if not plan.installments.filter(is_paid=False).exists():
                plan.status = EMIStatus.COMPLETED
                plan.save(update_fields=["status"])

        plan = EMIPlan.objects.prefetch_related(
            "installments", "installments__paid_from_account"
        ).get(pk=plan.pk)
        return Response(EMIPlanSerializer(plan).data, status=status.HTTP_200_OK)


class WorkbookPreviewView(APIView):
    """Parses uploaded .xlsx/.csv statement workbook and returns deduplicated preview rows."""

    def post(self, request):
        upload = request.FILES.get("file")
        if upload is None:
            return Response(
                {"detail": "Please upload an .xlsx or .csv file."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            preview = parse_statement_workbook(upload, upload.name, request.user)
        except Exception as exc:
            return Response(
                {"detail": f"Could not parse workbook: {exc}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(preview, status=status.HTTP_200_OK)


class WorkbookCommitView(APIView):
    """Commits reviewed workbook rows and EMI plans idempotently."""

    def post(self, request):
        rows = request.data.get("rows")
        if not isinstance(rows, list):
            return Response(
                {"detail": "'rows' list is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        emi_plans = request.data.get("emi_plans") or []
        result = commit_workbook_import(request.user, rows, emi_plans)
        return Response(result, status=status.HTTP_201_CREATED)


class MerchantTagRuleViewSet(viewsets.ModelViewSet):
    """CRUD for user-owned MerchantTagRule auto-tagging rules."""

    serializer_class = MerchantTagRuleSerializer
    pagination_class = None

    def get_queryset(self):
        return (
            MerchantTagRule.objects.filter(user=self.request.user)
            .select_related("category", "default_account")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BillRepaymentCreateView,
    CashReconcileView,
    CategoryViewSet,
    EMIListCreateView,
    EMIPayInstallmentView,
    HealthView,
    LoginView,
    MeView,
    MerchantTagRuleViewSet,
    PaymentAccountDetailView,
    PaymentAccountListCreateView,
    PaymentWayView,
    RefreshView,
    RegisterView,
    TransactionViewSet,
    WorkbookCommitView,
    WorkbookPreviewView,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("transactions", TransactionViewSet, basename="transaction")
router.register("merchant-rules", MerchantTagRuleViewSet, basename="merchant-rule")

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", RefreshView.as_view(), name="auth-refresh"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("payment-ways/", PaymentWayView.as_view(), name="payment-ways"),
    path("accounts/", PaymentAccountListCreateView.as_view(), name="account-list"),
    path("accounts/<int:pk>/", PaymentAccountDetailView.as_view(), name="account-detail"),
    path("accounts/<int:pk>/repay/", BillRepaymentCreateView.as_view(), name="account-repay"),
    path("accounts/<int:pk>/reconcile-cash/", CashReconcileView.as_view(), name="account-reconcile-cash"),
    path("emis/", EMIListCreateView.as_view(), name="emi-list"),
    path("emis/<int:pk>/pay-installment/", EMIPayInstallmentView.as_view(), name="emi-pay-installment"),
    path("import/workbook/preview/", WorkbookPreviewView.as_view(), name="import-workbook-preview"),
    path("import/workbook/commit/", WorkbookCommitView.as_view(), name="import-workbook-commit"),
    path("", include(router.urls)),
]

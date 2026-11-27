
from django.contrib import admin
from .models import (
    Customer,
    LoanApplication,
    RiskReview,
    LoanDisbursal,
    KYCVerification,
    DocumentReview,
    CustomerLogin,
)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        'customer_id',
        'full_name',
        'email',
        'account_type',
        'account_status',
    )
    search_fields = ('customer_id', 'full_name', 'email')
    list_filter = ('account_type', 'account_status')


@admin.register(LoanApplication)
class LoanApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'application_id',
        'customer',
        'loan_type',
        'loan_amount',
        'risk_level',
    )
    search_fields = ('application_id', 'customer__full_name')
    list_filter = ('loan_type', 'risk_level')


@admin.register(RiskReview)
class RiskReviewAdmin(admin.ModelAdmin):
    list_display = (
        'application',
        'review_priority',
        'review_outcome',
    )
    list_filter = ('review_priority', 'review_outcome')


@admin.register(LoanDisbursal)
class LoanDisbursalAdmin(admin.ModelAdmin):
    list_display = (
        'application',
        'decision',
        'disbursal_status',
    )
    list_filter = ('decision', 'disbursal_status')


@admin.register(KYCVerification)
class KYCVerificationAdmin(admin.ModelAdmin):
    list_display = ('customer', 'status')
    list_filter = ('status',)


@admin.register(DocumentReview)
class DocumentReviewAdmin(admin.ModelAdmin):
    list_display = ('customer', 'status')
    list_filter = ('status',)


@admin.register(CustomerLogin)
class CustomerLoginAdmin(admin.ModelAdmin):
    list_display = ('customer', 'user', 'created_at')
    search_fields = (
        'customer__customer_id',
        'customer__full_name',
        'user__username',
    )


from django.urls import path
from django.views.generic import TemplateView
from . import views
from . import customer_views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.staff_login, name='staff_login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.staff_logout, name='staff_logout'),

    # Customer Portal
    path('customer/login/', views.customer_login, name='customer_login'),
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('customer/logout/', views.customer_logout, name='customer_logout'),
    path(
        'customer/apply/',
        customer_views.customer_loan_application,
        name='customer_loan_application'
    ),

    # Legal and Information Pages
    path(
        'privacy-policy/',
        TemplateView.as_view(template_name='banking/privacy_policy.html'),
        name='privacy_policy'
    ),
    path(
        'terms-conditions/',
        TemplateView.as_view(template_name='banking/terms_conditions.html'),
        name='terms_conditions'
    ),

    # Retail Accounts
    path('accounts/', views.accounts, name='accounts'),
    path('accounts/customers/', views.customer_list, name='customer_list'),
    path('accounts/customers/add/', views.customer_add, name='customer_add'),
    path('accounts/customers/<int:customer_id>/edit/', views.customer_edit, name='customer_edit'),
    path('accounts/status/', views.account_status, name='account_status'),

    # Credit Risk
    path('credit-risk/', views.credit_risk, name='credit_risk'),
    path('credit-risk/applications/', views.loan_application_list, name='loan_application_list'),
    path('credit-risk/applications/add/', views.loan_application_add, name='loan_application_add'),
    path('credit-risk/applications/<int:application_id>/edit/', views.loan_application_edit, name='loan_application_edit'),
    path('credit-risk/assessments/', views.credit_assessments, name='credit_assessments'),
    path('credit-risk/reviews/', views.risk_reviews, name='risk_reviews'),
    path('credit-risk/reviews/<int:application_id>/', views.risk_review_edit, name='risk_review_edit'),

    # Loan Disbursal
    path('loan-disbursal/', views.loan_disbursal, name='loan_disbursal'),
    path('loan-disbursal/<int:application_id>/', views.loan_disbursal_edit, name='loan_disbursal_edit'),

    # Compliance
    path('compliance/', views.compliance, name='compliance'),
    path('compliance/kyc/', views.kyc_verification, name='kyc_verification'),
    path('compliance/kyc/<int:customer_id>/', views.kyc_verification_edit, name='kyc_verification_edit'),
    path('compliance/documents/', views.document_reviews, name='document_reviews'),
    path('compliance/documents/<int:customer_id>/', views.document_review_edit, name='document_review_edit'),
    path('compliance/status/', views.compliance_status, name='compliance_status'),
]

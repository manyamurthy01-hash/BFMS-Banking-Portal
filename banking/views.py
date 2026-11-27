
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import (
    Customer,
    LoanApplication,
    RiskReview,
    LoanDisbursal,
    KYCVerification,
    DocumentReview,
    CustomerLogin,
)

from .forms import (
    CustomerForm,
    LoanApplicationForm,
    LoanApplicationEditForm,
    RiskReviewForm,
    KYCVerificationForm,
    DocumentReviewForm,
)


# --------------------------------------------------
# ACCESS CONTROL
# --------------------------------------------------

def staff_required(view_func):
    """Allow access only to authenticated staff members."""

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect('customer_dashboard')

        return view_func(request, *args, **kwargs)

    return wrapper


# --------------------------------------------------
# WORKFLOW CHECKS
# --------------------------------------------------

def get_disbursal_workflow(application):
    customer = application.customer

    risk_review = RiskReview.objects.filter(
        application=application
    ).first()

    kyc_record = KYCVerification.objects.filter(
        customer=customer
    ).first()

    document_record = DocumentReview.objects.filter(
        customer=customer
    ).first()

    assessment_complete = application.risk_level != 'Pending'

    review_complete = (
        risk_review is not None
        and risk_review.review_outcome == 'Accepted'
    )

    kyc_complete = (
        kyc_record is not None
        and kyc_record.status == 'Verified'
    )

    documents_complete = (
        document_record is not None
        and document_record.status == 'Complete'
    )

    checks = [
        {
            'label': 'Credit Risk Assessment',
            'status': (
                application.get_risk_level_display()
                if assessment_complete
                else 'Pending Assessment'
            ),
            'complete': assessment_complete,
        },
        {
            'label': 'Risk Review',
            'status': (
                risk_review.get_review_outcome_display()
                if risk_review
                else 'Not Started'
            ),
            'complete': review_complete,
        },
        {
            'label': 'KYC Verification',
            'status': (
                kyc_record.get_status_display()
                if kyc_record
                else 'Not Started'
            ),
            'complete': kyc_complete,
        },
        {
            'label': 'Document Review',
            'status': (
                document_record.get_status_display()
                if document_record
                else 'Not Started'
            ),
            'complete': documents_complete,
        },
    ]

    blockers = []

    for check in checks:
        if not check['complete']:
            blockers.append(
                check['label'] + ': ' + check['status']
            )

    return {
        'checks': checks,
        'eligible': len(blockers) == 0,
        'blockers': blockers,
    }


def attach_disbursal_workflow(application):
    workflow = get_disbursal_workflow(application)

    application.workflow_checks = workflow['checks']
    application.is_eligible_for_disbursal = workflow['eligible']
    application.disbursal_blockers = workflow['blockers']

    return application


# --------------------------------------------------
# RISK CALCULATION
# --------------------------------------------------

def calculate_risk_level(application):
    score = application.credit_score
    income = application.annual_income
    amount = application.loan_amount

    if score >= 750 and amount <= income * 2:
        return 'Low'

    elif score >= 600 and amount <= income * 5:
        return 'Medium'

    else:
        return 'High'


# --------------------------------------------------
# HOME AND COMMON LOGIN
# --------------------------------------------------

def home(request):
    return render(request, 'banking/home.html')


def staff_login(request):
    """
    Common login for both staff and customers.
    The system identifies the account type automatically.
    """

    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('dashboard')

        if CustomerLogin.objects.filter(user=request.user).exists():
            return redirect('customer_dashboard')

        logout(request)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            # Staff account
            if user.is_staff:
                login(request, user)
                return redirect('dashboard')

            # Customer account
            if CustomerLogin.objects.filter(user=user).exists():
                login(request, user)
                return redirect('customer_dashboard')

        return render(request, 'banking/login.html', {
            'error': 'Invalid username or password. Please try again.'
        })

    return render(request, 'banking/login.html')


def customer_login(request):
    """
    Keep the old customer login URL working.
    Both account types now use the common login page.
    """
    return redirect('staff_login')


# --------------------------------------------------
# DASHBOARDS
# --------------------------------------------------

@staff_required
def dashboard(request):
    total_customers = Customer.objects.count()

    pending_applications = LoanApplication.objects.filter(
        risk_level='Pending'
    ).count()

    approved_loans = LoanDisbursal.objects.filter(
        decision='Approved'
    ).count()

    compliance_reviews = KYCVerification.objects.count()

    context = {
        'total_customers': total_customers,
        'pending_applications': pending_applications,
        'approved_loans': approved_loans,
        'compliance_reviews': compliance_reviews,
    }

    return render(request, 'banking/dashboard.html', context)


@login_required
def customer_dashboard(request):
    if request.user.is_staff:
        return redirect('dashboard')

    try:
        customer_record = request.user.customer_login

    except CustomerLogin.DoesNotExist:
        return redirect('home')

    customer = customer_record.customer

    applications = LoanApplication.objects.filter(
        customer=customer
    ).order_by('-created_at')

    try:
        kyc_record = customer.kyc_verification

    except KYCVerification.DoesNotExist:
        kyc_record = None

    try:
        document_record = customer.document_review

    except DocumentReview.DoesNotExist:
        document_record = None

    return render(
        request,
        'banking/customer_dashboard.html',
        {
            'customer': customer,
            'applications': applications,
            'kyc_record': kyc_record,
            'document_record': document_record,
        }
    )


@login_required
def staff_logout(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')


@login_required
def customer_logout(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')


# --------------------------------------------------
# RETAIL ACCOUNTS
# --------------------------------------------------

@staff_required
def accounts(request):
    customers = Customer.objects.all().order_by('-created_at')

    items = [
        {
            'title': 'Customer Records',
            'description': 'View all registered customer records.',
            'url': '/accounts/customers/',
            'count': customers.count()
        },
        {
            'title': 'Account Management',
            'description': 'Register a new customer account.',
            'url': '/accounts/customers/add/',
            'count': None
        },
        {
            'title': 'Account Status',
            'description': 'View customer account status details.',
            'url': '/accounts/status/',
            'count': None
        },
    ]

    return render(request, 'banking/department.html', {
        'department': 'Retail Accounts',
        'description': 'Manage customer profiles and banking account records.',
        'items': items
    })


@staff_required
def customer_list(request):
    customers = Customer.objects.all().order_by('-created_at')

    return render(
        request,
        'banking/customer_list.html',
        {'customers': customers}
    )


@staff_required
def customer_add(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('customer_list')

    else:
        form = CustomerForm()

    return render(request, 'banking/customer_form.html', {
        'form': form
    })


@staff_required
def customer_edit(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)

    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)

        if form.is_valid():
            form.save()
            return redirect('customer_list')

    else:
        form = CustomerForm(instance=customer)

    return render(request, 'banking/customer_form.html', {
        'form': form,
        'customer': customer,
        'is_edit': True
    })


@staff_required
def account_status(request):
    customers = Customer.objects.all().order_by('customer_id')

    return render(request, 'banking/account_status.html', {
        'customers': customers
    })


# --------------------------------------------------
# CREDIT RISK
# --------------------------------------------------

@staff_required
def credit_risk(request):
    applications = LoanApplication.objects.all()

    items = [
        {
            'title': 'Loan Applications',
            'description': 'View and register customer loan applications.',
            'url': '/credit-risk/applications/',
            'count': applications.count()
        },
        {
            'title': 'Credit Assessments',
            'description': 'View credit scores and assigned risk assessments.',
            'url': '/credit-risk/assessments/',
            'count': applications.count()
        },
        {
            'title': 'Risk Reviews',
            'description': 'Review risk outcomes, priorities, and staff notes.',
            'url': '/credit-risk/reviews/',
            'count': applications.count()
        },
    ]

    return render(request, 'banking/department.html', {
        'department': 'Credit Risk',
        'description': 'Review loan applications and assess borrower credit risk.',
        'items': items
    })


@staff_required
def loan_application_list(request):
    applications = LoanApplication.objects.select_related(
        'customer'
    ).order_by('-created_at')

    return render(request, 'banking/loan_application_list.html', {
        'applications': applications
    })


@staff_required
def loan_application_add(request):
    if request.method == 'POST':
        form = LoanApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.risk_level = calculate_risk_level(application)
            application.save()

            return redirect('loan_application_list')

    else:
        form = LoanApplicationForm()

    return render(request, 'banking/loan_application_form.html', {
        'form': form
    })


@staff_required
def loan_application_edit(request, application_id):
    application = get_object_or_404(
        LoanApplication.objects.select_related('customer'),
        pk=application_id
    )

    if request.method == 'POST':
        form = LoanApplicationEditForm(
            request.POST,
            instance=application
        )

        if form.is_valid():

            if form.changed_data:
                disbursal = LoanDisbursal.objects.filter(
                    application=application
                ).first()

                if (
                    disbursal
                    and disbursal.disbursal_status == 'Disbursed'
                ):
                    form.add_error(
                        None,
                        'This loan has already been disbursed. '
                        'Its financial details cannot be edited.'
                    )

                else:
                    updated_application = form.save(commit=False)

                    updated_application.risk_level = (
                        calculate_risk_level(updated_application)
                    )

                    updated_application.save()

                    review = RiskReview.objects.filter(
                        application=application
                    ).first()

                    if review:
                        review.review_outcome = 'Pending'
                        review.review_priority = 'Normal'
                        review.review_notes = ''
                        review.save()

                    if disbursal:
                        disbursal.decision = 'Pending'
                        disbursal.disbursal_status = 'Not Ready'
                        disbursal.notes = ''
                        disbursal.save()

                    return redirect('loan_application_list')

            else:
                return redirect('loan_application_list')

    else:
        form = LoanApplicationEditForm(instance=application)

    return render(request, 'banking/loan_application_edit.html', {
        'form': form,
        'application': application,
    })


@staff_required
def credit_assessments(request):
    applications = LoanApplication.objects.select_related(
        'customer'
    ).order_by('-created_at')

    return render(request, 'banking/credit_assessments.html', {
        'applications': applications
    })


@staff_required
def risk_reviews(request):
    applications = LoanApplication.objects.select_related(
        'customer'
    ).prefetch_related('risk_review').order_by('-created_at')

    return render(request, 'banking/risk_reviews.html', {
        'applications': applications
    })


@staff_required
def risk_review_edit(request, application_id):
    application = get_object_or_404(
        LoanApplication,
        pk=application_id
    )

    review, created = RiskReview.objects.get_or_create(
        application=application
    )

    if request.method == 'POST':
        form = RiskReviewForm(request.POST, instance=review)

        if form.is_valid():
            form.save()
            return redirect('risk_reviews')

    else:
        form = RiskReviewForm(instance=review)

    return render(request, 'banking/risk_review_form.html', {
        'form': form,
        'application': application
    })


# --------------------------------------------------
# LOAN DISBURSAL
# --------------------------------------------------

@staff_required
def loan_disbursal(request):
    applications = LoanApplication.objects.select_related(
        'customer'
    ).order_by('-created_at')

    for application in applications:
        record, created = LoanDisbursal.objects.get_or_create(
            application=application
        )

        application.disbursal_record = record
        attach_disbursal_workflow(application)

    return render(request, 'banking/loan_disbursal.html', {
        'applications': applications
    })


@staff_required
def loan_disbursal_edit(request, application_id):
    application = get_object_or_404(
        LoanApplication.objects.select_related('customer'),
        pk=application_id
    )

    record, created = LoanDisbursal.objects.get_or_create(
        application=application
    )

    attach_disbursal_workflow(application)

    if request.method == 'POST':
        decision = request.POST.get('decision', 'Pending')
        status = request.POST.get('disbursal_status', 'Not Ready')
        notes = request.POST.get('notes', '').strip()

        valid_decisions = dict(LoanDisbursal.DECISION_CHOICES)
        valid_statuses = dict(LoanDisbursal.DISBURSAL_STATUS_CHOICES)

        if decision not in valid_decisions or status not in valid_statuses:
            error = 'Please select valid options.'

        elif decision != 'Approved' and status in ('Ready', 'Disbursed'):
            error = (
                'Only an approved application can be marked '
                'Ready or Disbursed.'
            )

        elif (
            status in ('Ready', 'Disbursed')
            and not application.is_eligible_for_disbursal
        ):
            error = (
                'Disbursal is blocked. Complete the required '
                'Credit Risk and Compliance checks first.'
            )

        else:
            record.decision = decision
            record.disbursal_status = status
            record.notes = notes
            record.save()

            return redirect('loan_disbursal')

        record.decision = decision
        record.disbursal_status = status
        record.notes = notes

        return render(request, 'banking/loan_disbursal_edit.html', {
            'application': application,
            'record': record,
            'error': error,
            'workflow_checks': application.workflow_checks,
            'is_eligible': application.is_eligible_for_disbursal,
            'disbursal_blockers': application.disbursal_blockers,
        })

    return render(request, 'banking/loan_disbursal_edit.html', {
        'application': application,
        'record': record,
        'workflow_checks': application.workflow_checks,
        'is_eligible': application.is_eligible_for_disbursal,
        'disbursal_blockers': application.disbursal_blockers,
    })


# --------------------------------------------------
# COMPLIANCE
# --------------------------------------------------

@staff_required
def compliance(request):
    return render(request, 'banking/compliance.html')


@staff_required
def kyc_verification(request):
    customers = Customer.objects.all().order_by('customer_id')

    for customer in customers:
        record, created = KYCVerification.objects.get_or_create(
            customer=customer
        )

        customer.kyc_record = record

    return render(request, 'banking/kyc_verification.html', {
        'customers': customers
    })


@staff_required
def kyc_verification_edit(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)

    record, created = KYCVerification.objects.get_or_create(
        customer=customer
    )

    if request.method == 'POST':
        form = KYCVerificationForm(request.POST, instance=record)

        if form.is_valid():
            form.save()
            return redirect('kyc_verification')

    else:
        form = KYCVerificationForm(instance=record)

    return render(request, 'banking/kyc_verification_edit.html', {
        'customer': customer,
        'form': form
    })


@staff_required
def document_reviews(request):
    customers = Customer.objects.all().order_by('customer_id')

    for customer in customers:
        record, created = DocumentReview.objects.get_or_create(
            customer=customer
        )

        customer.document_record = record

    return render(request, 'banking/document_reviews.html', {
        'customers': customers
    })


@staff_required
def document_review_edit(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)

    record, created = DocumentReview.objects.get_or_create(
        customer=customer
    )

    if request.method == 'POST':
        form = DocumentReviewForm(request.POST, instance=record)

        if form.is_valid():
            form.save()
            return redirect('document_reviews')

    else:
        form = DocumentReviewForm(instance=record)

    return render(request, 'banking/document_review_edit.html', {
        'customer': customer,
        'form': form
    })


@staff_required
def compliance_status(request):
    customers = Customer.objects.all().order_by('customer_id')

    for customer in customers:
        kyc_record, created = KYCVerification.objects.get_or_create(
            customer=customer
        )

        document_record, created = DocumentReview.objects.get_or_create(
            customer=customer
        )

        customer.kyc_record = kyc_record
        customer.document_record = document_record

    return render(request, 'banking/compliance_status.html', {
        'customers': customers
    })

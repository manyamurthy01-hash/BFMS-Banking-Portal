from django.db import models


class Customer(models.Model):
    ACCOUNT_TYPES = [
        ('Savings', 'Savings'),
        ('Current', 'Current'),
    ]

    ACCOUNT_STATUS = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Blocked', 'Blocked'),
    ]

    customer_id = models.CharField(
        max_length=12,
        unique=True
    )
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    account_type = models.CharField(
        max_length=10,
        choices=ACCOUNT_TYPES
    )
    account_status = models.CharField(
        max_length=10,
        choices=ACCOUNT_STATUS,
        default='Active'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_id} - {self.full_name}"


class LoanApplication(models.Model):
    LOAN_TYPES = [
        ('Personal', 'Personal Loan'),
        ('Home', 'Home Loan'),
        ('Education', 'Education Loan'),
        ('Vehicle', 'Vehicle Loan'),
        ('Business', 'Business Loan'),
    ]

    RISK_LEVELS = [
        ('Pending', 'Pending Assessment'),
        ('Low', 'Low Risk'),
        ('Medium', 'Medium Risk'),
        ('High', 'High Risk'),
    ]

    application_id = models.CharField(
        max_length=15,
        unique=True
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='loan_applications'
    )
    loan_type = models.CharField(
        max_length=15,
        choices=LOAN_TYPES
    )
    loan_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    annual_income = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    credit_score = models.PositiveIntegerField()
    risk_level = models.CharField(
        max_length=10,
        choices=RISK_LEVELS,
        default='Pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.application_id} - {self.customer.full_name}"


class RiskReview(models.Model):
    REVIEW_PRIORITIES = [
        ('Low', 'Low Priority'),
        ('Normal', 'Normal Priority'),
        ('High', 'High Priority'),
    ]

    REVIEW_OUTCOMES = [
        ('Pending', 'Under Review'),
        ('Accepted', 'Review Completed'),
        ('More Info', 'More Information Required'),
        ('Escalated', 'Escalated for Further Review'),
    ]

    application = models.OneToOneField(
        LoanApplication,
        on_delete=models.CASCADE,
        related_name='risk_review'
    )
    review_priority = models.CharField(
        max_length=10,
        choices=REVIEW_PRIORITIES,
        default='Normal'
    )
    review_outcome = models.CharField(
        max_length=10,
        choices=REVIEW_OUTCOMES,
        default='Pending'
    )
    review_notes = models.TextField(
        blank=True,
        help_text='Enter notes about the review.'
    )
    reviewed_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Review - {self.application.application_id}"


class LoanDisbursal(models.Model):
    DECISION_CHOICES = [
        ('Pending', 'Pending Decision'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    DISBURSAL_STATUS_CHOICES = [
        ('Not Ready', 'Not Ready'),
        ('Ready', 'Ready for Disbursal'),
        ('Disbursed', 'Marked as Disbursed'),
    ]

    application = models.OneToOneField(
        LoanApplication,
        on_delete=models.CASCADE,
        related_name='disbursal'
    )
    decision = models.CharField(
        max_length=10,
        choices=DECISION_CHOICES,
        default='Pending'
    )
    disbursal_status = models.CharField(
        max_length=12,
        choices=DISBURSAL_STATUS_CHOICES,
        default='Not Ready'
    )
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Disbursal - {self.application.application_id}"


class KYCVerification(models.Model):
    KYC_STATUS_CHOICES = [
        ('Pending', 'Pending Verification'),
        ('Verified', 'Verified'),
        ('Rejected', 'Rejected'),
        ('More Info', 'More Information Required'),
    ]

    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name='kyc_verification'
    )
    status = models.CharField(
        max_length=10,
        choices=KYC_STATUS_CHOICES,
        default='Pending'
    )
    staff_notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"KYC - {self.customer.customer_id}"


class DocumentReview(models.Model):
    DOCUMENT_STATUS_CHOICES = [
        ('Pending', 'Pending Review'),
        ('Complete', 'Review Complete'),
        ('Missing', 'Documents Missing'),
        ('Rejected', 'Rejected'),
    ]

    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name='document_review'
    )
    status = models.CharField(
        max_length=10,
        choices=DOCUMENT_STATUS_CHOICES,
        default='Pending'
    )
    staff_notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Documents - {self.customer.customer_id}"


class CustomerLogin(models.Model):
    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name='customer_login'
    )
    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='customer_login'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Customer Login - {self.customer.full_name}"

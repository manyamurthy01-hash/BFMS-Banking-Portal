
from django import forms
from .models import (
    Customer,
    LoanApplication,
    RiskReview,
    KYCVerification,
    DocumentReview,
)


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'customer_id',
            'full_name',
            'email',
            'phone',
            'account_type',
            'account_status',
        ]

        widgets = {
            'customer_id': forms.TextInput(attrs={
                'placeholder': 'Enter customer ID',
            }),
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter full name',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter phone number',
            }),
        }


class LoanApplicationForm(forms.ModelForm):
    class Meta:
        model = LoanApplication
        fields = [
            'application_id',
            'customer',
            'loan_type',
            'loan_amount',
            'annual_income',
            'credit_score',
        ]

        widgets = {
            'application_id': forms.TextInput(attrs={
                'placeholder': 'Enter application ID',
            }),
            'loan_amount': forms.NumberInput(attrs={
                'min': '1',
                'step': '0.01',
                'placeholder': 'Enter loan amount',
            }),
            'annual_income': forms.NumberInput(attrs={
                'min': '1',
                'step': '0.01',
                'placeholder': 'Enter annual income',
            }),
            'credit_score': forms.NumberInput(attrs={
                'min': '300',
                'max': '900',
                'placeholder': 'Enter credit score',
            }),
        }


class CustomerLoanApplicationForm(forms.ModelForm):
    class Meta:
        model = LoanApplication
        fields = [
            'loan_type',
            'loan_amount',
            'annual_income',
            'credit_score',
        ]

        widgets = {
            'loan_type': forms.Select(),
            'loan_amount': forms.NumberInput(attrs={
                'min': '1',
                'step': '0.01',
                'placeholder': 'Enter requested loan amount',
            }),
            'annual_income': forms.NumberInput(attrs={
                'min': '1',
                'step': '0.01',
                'placeholder': 'Enter your annual income',
            }),
            'credit_score': forms.NumberInput(attrs={
                'min': '300',
                'max': '900',
                'placeholder': 'Enter your credit score',
            }),
        }

    def clean_loan_amount(self):
        amount = self.cleaned_data['loan_amount']
        if amount <= 0:
            raise forms.ValidationError(
                'Loan amount must be greater than zero.'
            )
        return amount

    def clean_annual_income(self):
        income = self.cleaned_data['annual_income']
        if income <= 0:
            raise forms.ValidationError(
                'Annual income must be greater than zero.'
            )
        return income

    def clean_credit_score(self):
        score = self.cleaned_data['credit_score']
        if score < 300 or score > 900:
            raise forms.ValidationError(
                'Credit score must be between 300 and 900.'
            )
        return score


class LoanApplicationEditForm(forms.ModelForm):
    class Meta:
        model = LoanApplication
        fields = [
            'loan_type',
            'loan_amount',
            'annual_income',
            'credit_score',
        ]

        widgets = {
            'loan_amount': forms.NumberInput(attrs={
                'min': '1',
                'step': '0.01',
                'placeholder': 'Enter loan amount',
            }),
            'annual_income': forms.NumberInput(attrs={
                'min': '1',
                'step': '0.01',
                'placeholder': 'Enter annual income',
            }),
            'credit_score': forms.NumberInput(attrs={
                'min': '300',
                'max': '900',
                'placeholder': 'Enter credit score',
            }),
        }

    def clean_loan_amount(self):
        amount = self.cleaned_data['loan_amount']
        if amount <= 0:
            raise forms.ValidationError(
                'Loan amount must be greater than zero.'
            )
        return amount

    def clean_annual_income(self):
        income = self.cleaned_data['annual_income']
        if income <= 0:
            raise forms.ValidationError(
                'Annual income must be greater than zero.'
            )
        return income

    def clean_credit_score(self):
        score = self.cleaned_data['credit_score']
        if score < 300 or score > 900:
            raise forms.ValidationError(
                'Credit score must be between 300 and 900.'
            )
        return score


class RiskReviewForm(forms.ModelForm):
    class Meta:
        model = RiskReview
        fields = [
            'review_priority',
            'review_outcome',
            'review_notes',
        ]

        widgets = {
            'review_notes': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Enter notes about the risk review',
            }),
        }


class KYCVerificationForm(forms.ModelForm):
    class Meta:
        model = KYCVerification
        fields = [
            'status',
            'staff_notes',
        ]

        widgets = {
            'staff_notes': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Enter KYC verification notes',
            }),
        }


class DocumentReviewForm(forms.ModelForm):
    class Meta:
        model = DocumentReview
        fields = [
            'status',
            'staff_notes',
        ]

        widgets = {
            'staff_notes': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Enter document review notes',
            }),
        }

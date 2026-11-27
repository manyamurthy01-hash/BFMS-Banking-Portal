
import uuid

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import CustomerLogin, LoanApplication, LoanDisbursal
from .forms import CustomerLoanApplicationForm


@login_required
def customer_loan_application(request):
    if request.user.is_staff:
        return redirect('dashboard')

    try:
        customer_record = CustomerLogin.objects.select_related(
            'customer'
        ).get(user=request.user)
    except CustomerLogin.DoesNotExist:
        return redirect('home')

    customer = customer_record.customer

    if request.method == 'POST':
        form = CustomerLoanApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.customer = customer
            application.application_id = (
                'LOAN' + uuid.uuid4().hex[:8].upper()
            )
            application.risk_level = 'Pending'
            application.save()

            LoanDisbursal.objects.create(
                application=application,
                decision='Pending',
                disbursal_status='Not Ready'
            )

            return redirect('customer_dashboard')
    else:
        form = CustomerLoanApplicationForm()

    return render(
        request,
        'banking/customer_loan_application_form.html',
        {
            'form': form,
            'customer': customer,
        }
    )

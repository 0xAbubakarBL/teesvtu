from decimal import Decimal
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import requests, uuid
from .methods import get_info, make_data_purchase, make_airtime_purchase, make_purchase
from .models import MobileDataPlans, MobileOperators, InternetOperators, InternetSubscription, DiscosOperators, DiscosSubscription, CableTVOperators, CableTVSubscription, Deposits, Withdrawals, Transactions
from itertools import chain
from operator import attrgetter
from django.db import models
from django.core.exceptions import ImproperlyConfigured
from .forms import UserProfileForm

def landing_page(request):
    return render(request, 'landing_page/index.html')

def paystack_headers():
    if not settings.PAYSTACK_SECRET_KEY:
        raise ImproperlyConfigured("Set PAYSTACK_SECRET_KEY before using Paystack services.")
    return {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json"
    }

def get_bank_list():
    """Fetch list of supported banks from Paystack."""
    url = f"{settings.PAYSTACK_API_BASE_URL}/bank"
    response = requests.get(url, headers=paystack_headers())
    print("STATUS CODE:", response.status_code)
    try:
        data = response.json()
    except Exception as e:
        print("JSON ERROR:", e)
        return []

    if data.get("status"):
        return data["data"]
    return []

@login_required
def wallet(request):
    banks = get_bank_list()
    user = request.user

    deposits = Deposits.objects.filter(user=user).annotate(transaction_type=models.Value('deposit', output_field=models.CharField()))
    withdrawals = Withdrawals.objects.filter(user=user).annotate(transaction_type=models.Value('withdrawal', output_field=models.CharField()))
    deposits_withdrawals = sorted(
        chain(deposits, withdrawals),
        key=attrgetter('timestamp'),
        reverse=True  # latest first
    )
    transactions = Transactions.objects.filter(user=user).order_by('-timestamp')
    total_transaction_sum = transactions.aggregate(models.Sum('amount'))['amount__sum'] or Decimal('0.00')
    if request.method == "POST":
        action = request.POST.get("action")  # detect which form

        # 💰 Deposit Section
        if action == "deposit":
            amount = Decimal(str(request.POST.get("amount")))
            email = user.email
            reference = str(uuid.uuid4()).replace("-", "")[:12]

            data = {
                "email": email,
                "amount": int(amount * 100),  # Paystack expects amount in kobo
                "callback_url": request.build_absolute_uri(
                    f"/payment-success/{amount}"
                ),
                "reference": reference,
            }

            res = requests.post(
                f"{settings.PAYSTACK_API_BASE_URL}/transaction/initialize",
                headers=paystack_headers(),
                json=data,
            )
            response_data = res.json()
            auth_url = response_data["data"]["authorization_url"]
            return redirect(auth_url)

        # 💸 Withdrawal Section
        elif action == "withdraw":
            amount = Decimal(str(request.POST.get("amount")))
            bank_code = request.POST.get("bank_code")
            account_number = request.POST.get("account_number")

            if user.balance < amount:
                messages.error(request, "Insufficient balance ❌")
                return redirect("wallet")

            # For now, simulate success in test mode
            if settings.DEBUG:
                user.balance -= amount
                user.save()
                Withdrawals.objects.create(
                    user=user,
                    amount=amount,
                    bank_name=bank_code,
                    account_number=account_number,
                    status="paid",
                )
                messages.success(
                    request, f"Withdrawal of ₦{amount} simulated successfully ✅"
                )
                return redirect("wallet")
    # GET request
    return render(request, "wallet/index.html", {"banks": banks, "deposits_withdrawals": deposits_withdrawals, "transactions": transactions, "deposits": deposits, "withdrawals": withdrawals, "total_transaction_sum": total_transaction_sum})

@login_required
def mobile_data(request):
    mobile_operators = MobileOperators.objects.all()
    data_types = MobileDataPlans.DATA_TYPES
    if request.method == 'POST':
        mobile_operator_id = request.POST['mobile_operator']
        bundle_id = request.POST['data_bundle']
        phone_number = request.POST['phone_number']
        purchase = make_data_purchase(mobile_operator_id, bundle_id, phone_number, request)
        if purchase['responseCode'] == 0:
            create_transaction = Transactions.objects.create(
                name=f'Data purchase for {phone_number} - {bundle_id}',
                amount=purchase['amount'],
                beneficiary=phone_number,
                transaction_type='data purchase',
                user=request.user,
            )
            create_transaction.save()
            request.user.balance -= Decimal(purchase['amount'])
            request.user.save()
            messages.success(request, "Data Purchased Successfully - {}".format(purchase['message']))
            return redirect('wallet')
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('mobile_data')
    return render(request, 'mobile_data/index.html', {'mobile_operators': mobile_operators, 'data_types': data_types})

def filter_data_bundles(request):
    mobile_operator = request.GET.get('mobile_operator')
    bundles = MobileDataPlans.objects.filter(mobile_provider=mobile_operator)
    bundle_choices = [{'id': bundle.id, 'name': bundle.name} for bundle in bundles]
    return JsonResponse(bundle_choices, safe=False)

@login_required
def airtime(request):
    mobile_operators = MobileOperators.objects.all()
    if request.method == 'POST':
        print(request.POST)
        mobile_operator_id = request.POST['mobile_operator']
        amount = request.POST['airtime']
        phone_number = request.POST['phone_number']
        print(request.user.balance)
        print(amount)
        purchase = make_airtime_purchase(mobile_operator_id, amount, phone_number, request)
        if purchase['responseCode'] == 0:
            create_transaction = Transactions.objects.create(
                name=f'Airtime purchase for {phone_number} - {amount}',
                amount=purchase['amount'],
                beneficiary=phone_number,
                transaction_type='airtime_purchase',
                user=request.user,
            )
            create_transaction.save()
            request.user.balance -= Decimal(amount)
            request.user.save()
            messages.success(request, "Airtime Purchased Successfully - {}".format(purchase['message']))
            return redirect('wallet')
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('airtime purchase')
    return render(request, 'airtime/index.html', {'mobile_operators': mobile_operators})

@login_required
def internet(request):
    internet_providers = InternetOperators.objects.all()
    if request.method == 'POST':
        print(request.POST)
        provider = request.POST['internet_provider']
        merchant_reference = request.POST['account_number']
        service_code = request.POST['internet_sub']
        purchase = get_info(provider, merchant_reference, service_code)
        if purchase['responseCode'] == 0:
            user_name = purchase['customerName']
            messages.success(request, "Please Confirm Details - {}".format(purchase['message']))
            return redirect('confirm_internet_purchase', user_name, provider, merchant_reference, service_code)
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('internet')
    return render(request, 'internet/index.html', {'internet_providers': internet_providers})

def filter_internet_subs(request):
    internet_provider = request.GET.get('internet_provider')
    subs = InternetSubscription.objects.filter(operator__merchant_public_id=internet_provider)
    sub_choices = [{'id': sub.id, 'merchant_id': sub.code, 'name': sub.name, 'cynox_price': sub.cynox_price} for sub in subs]
    return JsonResponse(sub_choices, safe=False)

def confirm_internet_purchase(request, user_name, provider_id, account_number, bundle_id):
    provider = InternetOperators.objects.get(merchant_public_id=provider_id)
    bundle = InternetSubscription.objects.get(code=bundle_id)
    if request.method == 'POST':
        amount = request.POST['total_amount']
        purchase = make_purchase(provider.merchant_public_id, amount, account_number, bundle.code, request)
        if purchase['responseCode'] == 0:
            create_transaction = Transactions.objects.create(
                name=f'Internet purchase for {account_number} - {bundle.name}',
                amount=Decimal(purchase.get('amount', '0')),
                beneficiary=account_number,
                transaction_type='internet purchase',
                user=request.user,
            )
            create_transaction.save()
            request.user.balance -= Decimal(purchase['amount'])
            request.user.save()
            messages.success(request, "Purchase Successful - {}".format(purchase['message']))
            return redirect('wallet')
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('internet')
    return render(request, 'internet/purchase_internet_confirmation_form.html', {'user_name': user_name, 'provider':provider, 'bundle':bundle, 'account_number':account_number})

@login_required
def electricity(request):
    electricity_providers = DiscosOperators.objects.all()
    if request.method == 'POST':
        print(request.POST)
        provider = request.POST['electricity_provider']
        merchant_reference = request.POST['account_number']
        service_code = request.POST['electricity_sub']
        purchase = get_info(provider, merchant_reference, service_code)
        if purchase['responseCode'] == 0:
            user_name = purchase['customerName']
            messages.success(request, "Please Confirm Details - {}".format(purchase['message']))
            return redirect('confirm_electricity_purchase', user_name, provider, merchant_reference, service_code)
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('electricity')
    return render(request, 'electricity/index.html', {'electricity_providers': electricity_providers})

def filter_electricity_subs(request):
    electricity_provider = request.GET.get('electricity_provider')
    subs = DiscosSubscription.objects.filter(operator__merchant_public_id=electricity_provider)
    sub_choices = [{'id': sub.id, 'merchant_id': sub.code, 'name': sub.name, 'cynox_price': sub.cynox_price} for sub in subs]
    return JsonResponse(sub_choices, safe=False)

def confirm_electricity_purchase(request, user_name, provider_id, account_number, bundle_id):
    provider = DiscosOperators.objects.get(merchant_public_id=provider_id)
    bundle = DiscosSubscription.objects.get(code=bundle_id)
    if request.method == 'POST':
        amount = request.POST['total_amount']
        purchase = make_purchase(provider.merchant_public_id, amount, account_number, bundle.code, request)
        if purchase['responseCode'] == 0:
            create_transaction = Transactions.objects.create(
                name=f'Internet purchase for {account_number} - {bundle.name}',
                amount=Decimal(purchase.get('amount', '0')),
                beneficiary=account_number,
                transaction_type='electricity purchase',
                user=request.user,
            )
            create_transaction.save()
            request.user.balance -= Decimal(purchase['amount'])
            request.user.save()
            messages.success(request, "Purchase Successful - {}".format(purchase['message']))
            return redirect('wallet')
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('electricity')
    return render(request, 'electricity/purchase_electricity_confirmation_form.html', {'user_name': user_name, 'provider':provider, 'bundle':bundle, 'account_number':account_number})

@login_required
def cabletv(request):
    cabletv_providers = CableTVOperators.objects.all()
    if request.method == 'POST':
        print(request.POST)
        provider = request.POST['cabletv_provider']
        merchant_reference = request.POST['account_number']
        service_code = request.POST['cabletv_sub']
        purchase = get_info(provider, merchant_reference, service_code)
        if purchase['responseCode'] == 0:
            user_name = purchase['customerName']
            messages.success(request, "Please Confirm Details - {}".format(purchase['message']))
            return redirect('confirm_cabletv_purchase', user_name, provider, merchant_reference, service_code)
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('cabletv')
    return render(request, 'cabletv/index.html', {'cabletv_providers': cabletv_providers})

def filter_cabletv_subs(request):
    cabletv_provider = request.GET.get('cabletv_provider')
    subs = CableTVSubscription.objects.filter(operator__merchant_public_id=cabletv_provider)
    sub_choices = [{'id': sub.id, 'merchant_id': sub.code, 'name': sub.name, 'cynox_price': sub.cynox_price} for sub in subs]
    return JsonResponse(sub_choices, safe=False)

def confirm_cabletv_purchase(request, user_name, provider_id, account_number, bundle_id):
    provider = CableTVOperators.objects.get(merchant_public_id=provider_id)
    bundle = CableTVSubscription.objects.get(code=bundle_id)
    if request.method == 'POST':
        amount = request.POST['total_amount']
        purchase = make_purchase(provider.merchant_public_id, amount, account_number, bundle.code, request)
        if purchase['responseCode'] == 0:
            create_transaction = Transactions.objects.create(
                name=f'Internet purchase for {account_number} - {bundle.name}',
                amount=Decimal(purchase.get('amount', '0')),
                beneficiary=account_number,
                transaction_type='cable purchase',
                user=request.user,
            )
            create_transaction.save()
            request.user.balance -= Decimal(purchase['amount'])
            request.user.save()
            messages.success(request, "Purchase Successful - {}".format(purchase['message']))
            return redirect('wallet')
        else:
            messages.error(request, "Transaction Failed - {}".format(purchase['message']))
            return redirect('cabletv')
    return render(request, 'cabletv/purchase_cabletv_confirmation_form.html', {'user_name': user_name, 'provider':provider, 'bundle':bundle, 'account_number':account_number})

@login_required
def purchases(request):
    transactions = Transactions.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'transactions/purchases.html', {'transactions': transactions})

@login_required
def deposits_withdrawals(request):
    user = request.user
    deposits = Deposits.objects.filter(user=user).annotate(transaction_type=models.Value('deposit', output_field=models.CharField()))
    withdrawals = Withdrawals.objects.filter(user=user).annotate(transaction_type=models.Value('withdrawal', output_field=models.CharField()))
    deposits_withdrawals = sorted(
        chain(deposits, withdrawals),
        key=attrgetter('timestamp'),
        reverse=True  # latest first
    )
    return render(request, 'transactions/deposits_withdrawals.html', {'deposits_withdrawals': deposits_withdrawals})

@login_required
def profile(request):
    if request.method == 'POST':
        # instance=request.user tells Django which record to update
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile') # Adjust to your URL name
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'profile/index.html', {'form': form})

def payment_success(request, amount):
    deposit = Deposits.objects.create(
        user = request.user,
        amount = amount,
        reference = str(uuid.uuid4()).replace("-", "")[:12],
        status = 'successful'
    )
    deposit.save()
    request.user.balance += Decimal(amount)
    request.user.save()
    messages.success(request, f"You have successfully deposited ₦{amount}!")
    return redirect('wallet')


import requests
import uuid

from .models import MobileDataPlans
from .integrations import CPS_API_BASE_URL as BASE_URL, cps_headers

def get_unique_reference_number():
    return str(uuid.uuid4())

def get_info(provider, merchant_reference, service_code):
    url = f'{BASE_URL}account/'
    data = {
        "referenceNumber": get_unique_reference_number(),
        "merchantAccount": provider,
        "merchantReferenceNumber":merchant_reference,
        "merchantServiceProductCode":service_code
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        print(response.json())
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for data bundles:", e)
        print("Response content:", response.text)
        return None
    
def make_data_purchase(mobile_operator_id, bundle_id, phone_number, request):
    data_bundle = MobileDataPlans.objects.get(id=int(bundle_id))
    url = f'{BASE_URL}data/'
    data = {
        "referenceNumber": get_unique_reference_number(),
        "mobileOperatorPublicId": mobile_operator_id,
        "mobileOperatorServiceId": data_bundle.service_id,
        "amount": str(data_bundle.service_price),
        "currency": "NGN",
        "destinationPhoneNumber": str(phone_number),
        "isSuppressRecipientMessages": True,
        "isDataBundle":True
    }
    user_balance = request.user.balance
    if user_balance < data_bundle.service_price:
        return {
            'responseCode': 99,
            'message': 'Insufficient balance to complete the purchase.'
        }
    else:
        response = requests.post(url, headers=cps_headers(), json=data)
        try:
            data = response.json()
            data['amount'] = data_bundle.service_price  # Add the amount to the response data
            return data
        except requests.exceptions.JSONDecodeError as e:
            print("Error decoding JSON for data bundles:", e)
            print("Response content:", response.text)
            return None
    
def make_airtime_purchase(mobile_operator_id, amount, phone_number, request):
    url = f'{BASE_URL}airtime/'
    data = {
        "referenceNumber": get_unique_reference_number(),
        "mobileOperatorPublicId": mobile_operator_id,
        "mobileOperatorServiceId": "",
        "amount": amount,
        "destinationPhoneNumber": phone_number,
        "isSuppressRecipientMessages": True,
        "isDataBundle":False
    }
    user_balance = request.user.balance
    if user_balance < float(amount):
        return {
            'responseCode': 99,
            'message': 'Insufficient balance to complete the purchase.'
        }
    else:
        response = requests.post(url, headers=cps_headers(), json=data)
        try:
            data = response.json()
            data['amount'] = amount  # Add the amount to the response data
            return data
        except requests.exceptions.JSONDecodeError as e:
            print("Error decoding JSON for data bundles:", e)
            print("Response content:", response.text)
            return None
        
def make_purchase(provider, amount, reference_number, service_code, request):
    url = f'{BASE_URL}purchase/'
    data = {
        "merchantReferenceNumber": get_unique_reference_number(),
        "amount": amount,
        "merchantAccount": provider,
        "referenceNumber": reference_number,
        "merchantService": service_code
    }
    user_balance = request.user.balance
    if user_balance < float(amount):
        return {
            'responseCode': 99,
            'message': 'Insufficient balance to complete the purchase.'
        }
    else:
        response = requests.post(url, headers=cps_headers(), json=data)
        try:
            data = response.json()
            data['amount'] = amount  # Add the amount to the response data
            print(data)
            return data
        except requests.exceptions.JSONDecodeError as e:
            print("Error decoding JSON for data bundles:", e)
            print("Response content:", response.text)
            return None
        
import requests
import uuid
from .models import MobileOperators, DiscosOperators, InternetOperators, MobileDataPlans, DiscosSubscription, InternetSubscription
from .integrations import CPS_API_BASE_URL as BASE_URL, cps_headers

def get_unique_reference_number():
    return str(uuid.uuid4())

def get_telecom_operators():
    url = f'{BASE_URL}telcos/'
    data = {
        "referenceNumber": get_unique_reference_number()
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for telecom operators:", e)
        print("Response content:", response.text)
        return None

def get_data_bundles(operator_public_id):
    url = f'{BASE_URL}bundles/'
    data = {
        "referenceNumber": get_unique_reference_number(),
        "operatorPublicId": operator_public_id
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for data bundles:", e)
        print("Response content:", response.text)
        return None

def buy_data(reference_number, operator_public_id, service_id, amount, phone_number):
    url = f'{BASE_URL}data/'
    data = {
        "referenceNumber": reference_number,
        "mobileOperatorPublicId": operator_public_id,
        "mobileOperatorServiceId": service_id,
        "amount": amount,
        "currency": "NGN",
        "destinationPhoneNumber": phone_number,
        "isSuppressRecipientMessages": True,
        "isDataBundle": True
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for buy data:", e)
        print("Response content:", response.text)
        return None

def get_cabletv_operators():
    url = f'{BASE_URL}cabletv/'
    data = {
        "referenceNumber": get_unique_reference_number()
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for cable tv operators:", e)
        print("Response content:", response.text)
        return None

def get_discos_operators():
    url = f'{BASE_URL}discos/'
    data = {
        "referenceNumber": get_unique_reference_number()
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for discos operators:", e)
        print("Response content:", response.text)
        return None
    
def get_internet_operators():
    url = f'{BASE_URL}4gdata/'
    data = {
        "referenceNumber": get_unique_reference_number()
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for internet operators:", e)
        print("Response content:", response.text)
        return None

def get_subscriptions(merchant_public_id):
    url = f'{BASE_URL}services/'
    data = {
        "referenceNumber": get_unique_reference_number(),
        "merchantPublicId": merchant_public_id
    }
    response = requests.post(url, headers=cps_headers(), json=data)
    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("Error decoding JSON for subscriptions:", e)
        print("Response content:", response.text)
        return None
# Example usage:
def main():
    # Step 1: Get telecom operators
    operators = get_telecom_operators()
    operator_public_id = ['mobileOperatorCode']
    if operators:
        for operator in operators['mobileOperator']:
            name = operator['name']
            operator_public_id = operator['mobileOperatorCode']
            obj, created = MobileOperators.objects.update_or_create(
                name=name,
                operator_public_id=operator_public_id
            )
            if created:
                print(f'Created a new object: {obj}')
                print("Telecom Operators: {} --- {}".format(name, operator_public_id))
            else:
                print(f'Updated the existing object: {obj}')
                print("Telecom Operators: {} --- {}".format(name, operator_public_id))
            bundles = get_data_bundles(operator_public_id)
            if bundles:
                for bundle in bundles['mobileOperatorServices']:
                    service_name = bundle['serviceName']
                    service_id = bundle['serviceId']
                    amount = bundle['servicePrice']
                    print("-----Bundles: {} --- {} --- {}".format(service_name, service_id, amount))
    else:
        print("Failed to retrieve telecom operators.")

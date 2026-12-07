import requests
import uuid

import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
django.setup()
from app.models import MobileOperators, DiscosOperators, InternetOperators, CableTVOperators, MobileDataPlans, DiscosSubscription, InternetSubscription, CableTVSubscription
from app.integrations import CPS_API_BASE_URL as BASE_URL, cps_headers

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

# Step 1: Get telecom operators
operators = get_telecom_operators()
operator_public_id = ['mobileOperatorCode']
if operators:
    for operator in operators['mobileOperator']:
        name = operator['name']
        operator_public_id = operator['mobileOperatorCode']
        obj, created = MobileOperators.objects.update_or_create(
            name=name,
            mobile_operator_code=operator_public_id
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
                sub_obj, sub_created = MobileDataPlans.objects.update_or_create(
                    name=service_name,
                    service_id=service_id,
                    service_price=amount,
                    mobile_provider=obj,
                    cynox_price=amount
                )
                if sub_created:
                    print(f'-----Created a new object: {obj}')
                    print("-----Bundles: {} --- {} --- {}".format(service_name, service_id, amount))
                else:
                    print(f'-----Updated the existing object: {obj}')
                    print("-----Bundles: {} --- {} --- {}".format(service_name, service_id, amount))
    
# Step 2: Get cabletv operators     
cabletv_operators = get_cabletv_operators()
if cabletv_operators:
    for operator in cabletv_operators['merchants']:
        name = operator['name']
        display_name = operator['displayName']
        merchant_public_id = operator['uuid']
        obj, created = CableTVOperators.objects.update_or_create(
            name=name,
            display_name=display_name,
            merchant_public_id=merchant_public_id
        )
        if created:
            print(f'Created a new object: {obj}')
            print("Cable Tv: {} --- {} --- {}".format(name, display_name, merchant_public_id))
        else:
            print(f'Updated the existing object: {obj}')
            print("Cable Tv: {} --- {} --- {}".format(name, display_name, merchant_public_id))
        subscriptions = get_subscriptions(merchant_public_id)
        if subscriptions:
            for subscription in subscriptions['services']:
                service_name = subscription['name']
                code = subscription['code']
                price = subscription['price']
                short_code = subscription['shortCode']
                sub_obj, sub_created = CableTVSubscription.objects.update_or_create(
                    name=service_name,
                    code=code,
                    price=price,
                    short_code=short_code,
                    operator=obj,
                    cynox_price=price
                )
                if sub_created:
                    print(f'-----Created a new object: {obj}')
                    print("-----Subscriptions: {} --- {} --- {} --- {}".format(name, code, price, short_code))
                else:
                    print(f'-----Updated the existing object: {obj}')
                    print("-----Subscriptions: {} --- {} --- {} --- {}".format(name, code, price, short_code))

# Step 3: Get discos operators     
discos_operators = get_discos_operators()
if discos_operators:
    for operator in discos_operators['merchants']:
        name = operator['name']
        display_name = operator['displayName']
        merchant_public_id = operator['uuid']
        obj, created = DiscosOperators.objects.update_or_create(
            name=name,
            display_name=display_name,
            merchant_public_id=merchant_public_id
        )
        if created:
            print(f'Created a new object: {obj}')
            print("DISCOS: {} --- {} --- {}".format(name, display_name, merchant_public_id))
        else:
            print(f'Updated the existing object: {obj}')
            print("DISCOS: {} --- {} --- {}".format(name, display_name, merchant_public_id))
        subscriptions = get_subscriptions(merchant_public_id)
        if subscriptions:
            for subscription in subscriptions['services']:
                service_name = subscription['name']
                code = subscription['code']
                price = subscription['price']
                short_code = subscription['shortCode']
                for subscription in subscriptions['services']:
                    service_name = subscription['name']
                    code = subscription['code']
                    price = subscription['price']
                    short_code = subscription['shortCode']
                    sub_obj, sub_created = DiscosSubscription.objects.update_or_create(
                        name=service_name,
                        code=code,
                        price=price,
                        short_code=short_code,
                        operator=obj,
                        cynox_price=price
                    )
                    if sub_created:
                        print(f'-----Created a new object: {obj}')
                        print("-----Subscriptions: {} --- {} --- {} --- {}".format(name, code, price, short_code))
                    else:
                        print(f'-----Updated the existing object: {obj}')
                        print("-----Subscriptions: {} --- {} --- {} --- {}".format(name, code, price, short_code))

# Step 5: Get internet operators     
internet_operators = get_internet_operators()
if internet_operators:
    for operator in internet_operators['merchants']:
        name = operator['name']
        display_name = operator['displayName']
        merchant_public_id = operator['uuid']
        obj, created = InternetOperators.objects.update_or_create(
            name=name,
            display_name=display_name,
            merchant_public_id=merchant_public_id
        )
        if created:
            print(f'Created a new object: {obj}')
            print("INTERNET: {} --- {} --- {}".format(name, display_name, merchant_public_id))
        else:
            print(f'Updated the existing object: {obj}')
            print("INTERNET: {} --- {} --- {}".format(name, display_name, merchant_public_id))
        subscriptions = get_subscriptions(merchant_public_id)
        if subscriptions:
            for subscription in subscriptions['services']:
                service_name = subscription['name']
                code = subscription['code']
                price = subscription['price']
                short_code = subscription['shortCode']
                for subscription in subscriptions['services']:
                    service_name = subscription['name']
                    code = subscription['code']
                    price = subscription['price']
                    short_code = subscription['shortCode']
                    sub_obj, sub_created = InternetSubscription.objects.update_or_create(
                        name=service_name,
                        code=code,
                        price=price,
                        short_code=short_code,
                        operator=obj,
                        cynox_price=price
                    )
                    if sub_created:
                        print(f'-----Created a new object: {obj}')
                        print("-----Subscriptions: {} --- {} --- {} --- {}".format(name, code, price, short_code))
                    else:
                        print(f'-----Updated the existing object: {obj}')
                        print("-----Subscriptions: {} --- {} --- {} --- {}".format(name, code, price, short_code))

else:
    print("Failed to retrieve telecom operators.")

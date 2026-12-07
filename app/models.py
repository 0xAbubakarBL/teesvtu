from django.db import models
from users.models import CustomUser
# Create your models here.
#Mobile Data
############
class MobileOperators(models.Model):
    name = models.CharField(max_length=255)
    mobile_operator_code = models.CharField(max_length=255, unique=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'mobile_operator_code'], name='unique_mobile_operators')
        ]

    def __str__(self):
        return self.name
    
class MobileDataPlans(models.Model):
    DATA_TYPES = (
        ('sme', 'SME'),
        ('gifting', 'GIFTING'),
        ('corporate_gifting', 'CORPORATE GIFTING')
    )

    name = models.CharField(max_length=255)
    service_id = models.CharField(max_length=255, unique=True)
    service_price = models.FloatField()
    mobile_provider = models.ForeignKey(MobileOperators, on_delete=models.CASCADE)
    cynox_price = models.FloatField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'service_id'], name='unique_data_plans')
        ]

    def __str__(self):
        return self.name
    
class CableTVOperators(models.Model):
    name = models.CharField(max_length=255)
    display_name = models.CharField(max_length=255)
    merchant_public_id = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'merchant_public_id'], name='unique_cabletv_operators')
        ]

    def __str__(self):
        return self.name
    
class CableTVSubscription(models.Model):
    name  = models.CharField(max_length=255)
    code =models.CharField(max_length=255)
    price = models.FloatField()
    short_code = models.CharField(max_length=255)
    operator = models.ForeignKey(CableTVOperators, on_delete=models.CASCADE)
    cynox_price = models.FloatField()

    def __str__(self):
        return self.name
    
class DiscosOperators(models.Model):
    name = models.CharField(max_length=255)
    display_name = models.CharField(max_length=255)
    merchant_public_id = models.CharField(max_length=255, unique=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'merchant_public_id'], name='unique_discos')
        ]

    def __str__(self):
        return self.name
    
class DiscosSubscription(models.Model):
    name  = models.CharField(max_length=255)
    code =models.CharField(max_length=255)
    price = models.FloatField()
    short_code = models.CharField(max_length=255)
    operator = models.ForeignKey(DiscosOperators, on_delete=models.CASCADE)
    cynox_price = models.FloatField()

    def __str__(self):
        return self.name
    
class InternetOperators(models.Model):
    name = models.CharField(max_length=255)
    display_name = models.CharField(max_length=255)
    merchant_public_id = models.CharField(max_length=255, unique=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'merchant_public_id'], name='unique_internet_operators')
        ]

    def __str__(self):
        return self.name
    
class InternetSubscription(models.Model):
    name  = models.CharField(max_length=255)
    code =models.CharField(max_length=255)
    price = models.FloatField()
    short_code = models.CharField(max_length=255)
    operator = models.ForeignKey(InternetOperators, on_delete=models.CASCADE)
    cynox_price = models.FloatField()

    def __str__(self):
        return self.name

class Deposits(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    amount = models.FloatField()
    reference = models.CharField(max_length=255, unique=True)
    status = models.CharField(max_length=50, default='pending')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"

class Withdrawals(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    amount = models.FloatField()
    account_number = models.CharField(max_length=255)
    bank_name = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default='pending')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"
   
class Transactions(models.Model):
    name = models.CharField(max_length=255)
    amount = models.CharField(max_length=255)
    beneficiary = models.CharField(max_length=255)
    transaction_type = models.CharField(max_length=255)  # 'airtime' or 'mobile data', 'etc'
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Groups(models.Model):
    name = models.CharField(max_length=255)
    service_name = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class GroupUsers(models.Model):
    name = models.CharField(max_length=255)
    amount = models.CharField(max_length=255)
    network = models.CharField(max_length=255)
    
    def __str__(self):
        return self.name
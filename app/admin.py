from django.contrib import admin
from .models import MobileDataPlans,  MobileOperators, DiscosOperators, DiscosSubscription, InternetOperators, InternetSubscription, CableTVOperators, CableTVSubscription, Deposits, Withdrawals, Transactions

admin.site.register(MobileOperators)
admin.site.register(MobileDataPlans)
admin.site.register(DiscosOperators)
admin.site.register(DiscosSubscription)
admin.site.register(InternetOperators)
admin.site.register(InternetSubscription)
admin.site.register(CableTVOperators)
admin.site.register(CableTVSubscription)
admin.site.register(Deposits)
admin.site.register(Withdrawals)
admin.site.register(Transactions)

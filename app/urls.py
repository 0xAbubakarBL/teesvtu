from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('wallet', views.wallet, name='wallet'),
    path('mobile_data', views.mobile_data, name='mobile_data'),
    path('filter-data-bundles/', views.filter_data_bundles, name='filter_data_bundles'),
    path('airtime', views.airtime, name='airtime'),
    path('internet', views.internet, name='internet'),
    path('filter-internet-subs/', views.filter_internet_subs, name='filter_internet_subs'),
    path('confirm_internet_purchase/<str:user_name>/<str:provider_id>/<str:account_number>/<str:bundle_id>', views.confirm_internet_purchase, name='confirm_internet_purchase'),
    path('electricity', views.electricity, name='electricity'),
    path('filter-electricity-subs/', views.filter_electricity_subs, name='filter_electricity_subs'),
    path('confirm_electricity_purchase/<str:user_name>/<str:provider_id>/<str:account_number>/<str:bundle_id>', views.confirm_electricity_purchase, name='confirm_electricity_purchase'),
    path('cabletv', views.cabletv, name='cabletv'),
    path('filter-cabletv-subs/', views.filter_cabletv_subs, name='filter_cabletv_subs'),
    path('confirm_cabletv_purchase/<str:user_name>/<str:provider_id>/<str:account_number>/<str:bundle_id>', views.confirm_cabletv_purchase, name='confirm_cabletv_purchase'),
    path('purchases', views.purchases, name='purchases'),
    path('deposits_withdrawals', views.deposits_withdrawals, name='deposits_withdrawals'),
    path('profile', views.profile, name='profile'),
    path('payment-success/<int:amount>/', views.payment_success, name='payment_success')
]
from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from .views import ListingViewSet, BookingViewSet

router = DefaultRouter()
router.register(r'listings', ListingViewSet, basename='listing')
router.register(r'bookings', BookingViewSet, basename='booking')

urlpatterns = [
   path('', include(router.urls)),
   path('payments/initiate/', views.initiate_payment, name='initiate-payment'),
   path('payments/verify/', views.verify_payment, name='verify-payment'),
   path('payments/success/', views.payment_success, name='payment-success'),
]
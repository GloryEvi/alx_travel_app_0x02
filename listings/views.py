from .tasks import send_payment_confirmation_email

from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .models import Listing, Booking
from .serializers import ListingSerializer, BookingSerializer

import requests
import os
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from .models import Listing, Booking, Payment
from datetime import datetime
import json


class ListingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Listing objects.
    Provides CRUD operations (Create, Read, Update, Delete) for property listings.
    """
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        """Get all listings"""
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """Create a new listing"""
        return super().create(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        """Get a specific listing by ID"""
        return super().retrieve(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """Update a listing completely"""
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        """Partially update a listing"""
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Delete a listing"""
        return super().destroy(request, *args, **kwargs)


class BookingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Booking objects.
    Provides CRUD operations (Create, Read, Update, Delete) for bookings.
    """
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        """Get all bookings"""
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """Create a new booking"""
        return super().create(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        """Get a specific booking by ID"""
        return super().retrieve(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """Update a booking completely"""
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        """Partially update a booking"""
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Delete a booking"""
        return super().destroy(request, *args, **kwargs)
    

@api_view(['POST'])
@permission_classes([AllowAny])
def initiate_payment(request):
    """
    Initiate payment for a booking using Chapa API
    """
    try:
        booking_id = request.data.get('booking_id')
        
        if not booking_id:
            return Response({
                'error': 'booking_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get the booking
        try:
            booking = Booking.objects.get(booking_id=booking_id)
        except Booking.DoesNotExist:
            return Response({
                'error': 'Booking not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check if payment already exists for this booking
        if Payment.objects.filter(booking=booking).exists():
            return Response({
                'error': 'Payment already exists for this booking'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create payment record
        payment = Payment.objects.create(
            booking=booking,
            amount=booking.total_price,
            currency='ETB'
        )
        
        # Prepare Chapa payment data
        chapa_data = {
            'amount': str(booking.total_price),
            'currency': 'ETB',
            'email': booking.guest.email,
            'first_name': booking.guest.first_name,
            'last_name': booking.guest.last_name,
            'phone_number': getattr(booking.guest, 'phone_number', ''),
            'tx_ref': str(payment.payment_id),
            'callback_url': request.build_absolute_uri('/api/payments/verify/'),
            'return_url': request.build_absolute_uri('/api/payments/success/'),
            'description': f'Payment for booking {booking.booking_id}',
            'customization': {
                'title': 'Payment',
                'description': f'Payment for {booking.listing.title}'
            }
        }
        
        # Make request to Chapa API
        headers = {
            'Authorization': f'Bearer {os.getenv("CHAPA_SECRET_KEY")}',
            'Content-Type': 'application/json'
        }
        
        #here
        response = requests.post(
            'https://api.chapa.co/v1/transaction/initialize',
            json=chapa_data,
            headers=headers
        )
        
        # Add debugging
        print(f"Chapa Response Status: {response.status_code}")
        print(f"Chapa Response Body: {response.text}")
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"Response Data: {response_data}")
            
            # Check if response has the expected structure
            if 'data' in response_data and response_data['data']:
                # Update payment with Chapa reference
                payment.chapa_reference = response_data['data'].get('tx_ref', str(payment.payment_id))
                payment.save()
                
                return Response({
                    'success': True,
                    'payment_id': payment.payment_id,
                    'checkout_url': response_data['data'].get('checkout_url', ''),
                    'message': 'Payment initiated successfully'
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'error': 'Invalid response structure from Chapa',
                    'details': response_data
                }, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({
                'error': 'Failed to initiate payment',
                'status_code': response.status_code,
                'details': response.text
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'error': 'An error occurred while initiating payment',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_payment(request):
    """
    Verify payment status with Chapa API
    """
    try:
        tx_ref = request.data.get('tx_ref')
        
        if not tx_ref:
            return Response({
                'error': 'tx_ref is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get payment record
        try:
            payment = Payment.objects.get(payment_id=tx_ref)
        except Payment.DoesNotExist:
            return Response({
                'error': 'Payment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Verify with Chapa
        headers = {
            'Authorization': f'Bearer {os.getenv("CHAPA_SECRET_KEY")}',
        }
        
        response = requests.get(
            f'https://api.chapa.co/v1/transaction/verify/{tx_ref}',
            headers=headers
        )
        
        if response.status_code == 200:
            response_data = response.json()
            chapa_status = response_data['data']['status']
            
            # Update payment status based on Chapa response
            if chapa_status == 'success':
                payment.status = 'completed'
                payment.booking.status = 'confirmed'
                payment.booking.save()
            elif chapa_status == 'failed':
                payment.status = 'failed'
            
            payment.transaction_id = response_data['data'].get('tx_ref')
            payment.payment_method = response_data['data'].get('payment_method', '')
            payment.save()
            
            return Response({
                'success': True,
                'payment_status': payment.status,
                'booking_status': payment.booking.status,
                'transaction_id': payment.transaction_id
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Failed to verify payment',
                'details': response.json()
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'error': 'An error occurred while verifying payment',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
@permission_classes([AllowAny])
def payment_success(request):
    """
    Endpoint that users are redirected to after successful payment
    """
    tx_ref = request.GET.get('tx_ref')
    
    if tx_ref:
        try:
            payment = Payment.objects.get(payment_id=tx_ref)
            
            # Auto-verify the payment
            headers = {
                'Authorization': f'Bearer {os.getenv("CHAPA_SECRET_KEY")}',
            }
            
            response = requests.get(
                f'https://api.chapa.co/v1/transaction/verify/{tx_ref}',
                headers=headers
            )
            
            if response.status_code == 200:
                response_data = response.json()
                chapa_status = response_data['data']['status']
                
                if chapa_status == 'success':
                    payment.status = 'completed'
                    payment.booking.status = 'confirmed'
                    payment.booking.save()
                    payment.save()

                    # Send confirmation email asynchronously
                    send_payment_confirmation_email.delay(str(payment.payment_id))
                    
                    return Response({
                        'success': True,
                        'message': 'Payment completed successfully!',
                        'booking_id': str(payment.booking.booking_id),
                        'payment_status': payment.status
                    }, status=status.HTTP_200_OK)
            
            return Response({
                'success': False,
                'message': 'Payment verification failed'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Payment.DoesNotExist:
            return Response({
                'error': 'Payment not found'
            }, status=status.HTTP_404_NOT_FOUND)
    
    return Response({
        'error': 'Transaction reference required'
    }, status=status.HTTP_400_BAD_REQUEST)
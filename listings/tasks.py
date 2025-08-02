from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Payment

@shared_task
def send_payment_confirmation_email(payment_id):
    """
    Send payment confirmation email to the user
    """
    try:
        payment = Payment.objects.get(payment_id=payment_id)
        booking = payment.booking
        guest = booking.guest
        
        subject = f'Payment Confirmation - Booking {str(booking.booking_id)[:8]}'
        
        message = f"""
        Dear {guest.first_name or guest.username},
        
        Your payment has been confirmed successfully!
        
        Booking Details:
        - Booking ID: {booking.booking_id}
        - Property: {booking.listing.title}
        - Location: {booking.listing.location}
        - Check-in: {booking.check_in_date}
        - Check-out: {booking.check_out_date}
        - Guests: {booking.number_of_guests}
        - Total Amount: ETB {payment.amount}
        - Payment ID: {payment.payment_id}
        
        Thank you for choosing ALX Travel App!
        
        Best regards,
        ALX Travel Team
        """
        
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[guest.email],
            fail_silently=False,
        )
        
        return f"Email sent successfully to {guest.email}"
        
    except Payment.DoesNotExist:
        return f"Payment {payment_id} not found"
    except Exception as e:
        return f"Failed to send email: {str(e)}"
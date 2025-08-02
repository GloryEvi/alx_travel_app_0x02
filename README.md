# ALX Travel App 0x02 - Payment Integration

A Django REST API travel booking application with integrated Chapa payment processing.

## Features

- Property listing management
- Booking system
- Secure payment processing with Chapa API
- Payment verification and status tracking
- Email notifications for successful payments
- Celery integration for background tasks

## Tech Stack

- **Backend**: Django, Django REST Framework
- **Database**: MySQL
- **Payment Gateway**: Chapa API
- **Task Queue**: Celery
- **Email**: Django's built-in email system
- **API Documentation**: drf-yasg (Swagger)

## Installation & Setup

### Prerequisites

- Python 3.8+
- MySQL
- Redis (for Celery)
- Chapa API account

### 1. Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/alx_travel_app_0x02.git
cd alx_travel_app_0x02
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the root directory:

```env
DEBUG=True
SECRET_KEY=your_secret_key_here
DB_NAME=alx_travel_db
DB_USER=root
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=3306

# Chapa API Keys
CHAPA_SECRET_KEY=your_chapa_secret_key
CHAPA_PUBLIC_KEY=your_chapa_public_key

# Email Configuration (Optional)
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

### 4. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

### 6. Start Celery Worker (Optional - for email notifications)

```bash
celery -A alx_travel_app worker --loglevel=info
```

## API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/listings/` | List all properties |
| POST | `/api/listings/` | Create new property |
| GET | `/api/listings/{id}/` | Get property details |
| PUT/PATCH | `/api/listings/{id}/` | Update property |
| DELETE | `/api/listings/{id}/` | Delete property |
| GET | `/api/bookings/` | List all bookings |
| POST | `/api/bookings/` | Create new booking |
| GET | `/api/bookings/{id}/` | Get booking details |
| PUT/PATCH | `/api/bookings/{id}/` | Update booking |
| DELETE | `/api/bookings/{id}/` | Delete booking |

### Payment Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/payments/initiate/` | Initiate payment for booking |
| POST | `/api/payments/verify/` | Verify payment status |
| GET | `/api/payments/success/` | Payment success callback |

### Documentation

- **Swagger UI**: `http://127.0.0.1:8000/swagger/`
- **API Root**: `http://127.0.0.1:8000/api/`

## Payment Integration

### 1. Initiate Payment

**Endpoint**: `POST /api/payments/initiate/`

**Request Body**:
```json
{
    "booking_id": "uuid-of-existing-booking"
}
```

**Response**:
```json
{
    "success": true,
    "payment_id": "payment-uuid",
    "checkout_url": "https://checkout.chapa.co/checkout/payment/...",
    "message": "Payment initiated successfully"
}
```

### 2. Verify Payment

**Endpoint**: `POST /api/payments/verify/`

**Request Body**:
```json
{
    "tx_ref": "payment-uuid"
}
```

**Response**:
```json
{
    "success": true,
    "payment_status": "completed",
    "booking_status": "confirmed",
    "transaction_id": "chapa-transaction-id"
}
```

### 3. Payment Success Callback

**Endpoint**: `GET /api/payments/success/?tx_ref=payment-uuid`

This endpoint is called by Chapa after successful payment completion.

## Database Models

### Payment Model

```python
class Payment(models.Model):
    payment_id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='ETB')
    transaction_id = models.CharField(max_length=255, blank=True)
    chapa_reference = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    payment_method = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

### Payment Status Options:
- `pending`: Payment initiated but not completed
- `completed`: Payment successful
- `failed`: Payment failed
- `cancelled`: Payment cancelled

## Testing

### Sample Test Flow

1. **Create a booking**:
```bash
curl -X POST http://127.0.0.1:8000/api/bookings/ \
  -H "Content-Type: application/json" \
  -d '{
    "listing": "listing-uuid",
    "guest": 1,
    "check_in_date": "2024-08-15",
    "check_out_date": "2024-08-20",
    "number_of_guests": 2,
    "total_price": "500.00"
  }'
```

2. **Initiate payment**:
```bash
curl -X POST http://127.0.0.1:8000/api/payments/initiate/ \
  -H "Content-Type: application/json" \
  -d '{"booking_id": "booking-uuid"}'
```

3. **Verify payment**:
```bash
curl -X POST http://127.0.0.1:8000/api/payments/verify/ \
  -H "Content-Type: application/json" \
  -d '{"tx_ref": "payment-uuid"}'
```

## Error Handling

The API includes comprehensive error handling for:

- Invalid booking IDs
- Duplicate payments
- Chapa API failures
- Network connectivity issues
- Database constraints

## Security Features

- Environment variable configuration for sensitive data
- API key protection
- Input validation
- Error message sanitization
- CORS headers configuration

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in environment variables
2. Configure proper email backend (SMTP)
3. Set up Redis for Celery
4. Use production database
5. Configure proper CORS settings
6. Set up SSL certificates

## Support

For issues and questions:
- Check the API documentation at `/swagger/`
- Review error logs in Django console
- Verify Chapa API credentials
- Ensure all environment variables are set


 
**Date**: August 2024  
**Version**: 1.0.0
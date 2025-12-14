from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
import razorpay
import hashlib
import hmac
import uuid
from datetime import datetime

from ..database import get_db
from ..models.payment import Payment, PaymentStatus
from ..models.appointment import Appointment, PaymentStatus as AppointmentPaymentStatus
from ..models.user import User
from ..schemas.payment import PaymentCreate, PaymentResponse, PaymentRequest, RazorpayOrderResponse, PaymentVerification
from ..routers.auth import get_current_active_user, get_admin_user
from ..core.config import settings

router = APIRouter()

# Initialize Razorpay client
razorpay_client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)

def verify_payment_signature(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str):
    generated_signature = hmac.new(
        settings.RAZORPAY_KEY_SECRET.encode('utf-8'),
        f"{razorpay_order_id}|{razorpay_payment_id}".encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(generated_signature, razorpay_signature)

@router.post("/create-order", response_model=RazorpayOrderResponse)
async def create_payment_order(
    payment_request: PaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        # Create Razorpay order
        order_data = {
            'amount': int(payment_request.amount * 100),  # Convert to paise
            'currency': payment_request.currency,
            'receipt': payment_request.receipt or str(uuid.uuid4()),
            'notes': payment_request.notes or {}
        }
        
        razorpay_order = razorpay_client.order.create(order_data)
        return razorpay_order
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create payment order: {str(e)}")

@router.post("/verify", response_model=PaymentResponse)
async def verify_payment(
    payment_verification: PaymentVerification,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify signature
    if not verify_payment_signature(
        payment_verification.razorpay_order_id,
        payment_verification.razorpay_payment_id,
        payment_verification.razorpay_signature
    ):
        raise HTTPException(status_code=400, detail="Invalid payment signature")
    
    # Get Razorpay payment details
    try:
        razorpay_payment = razorpay_client.payment.fetch(payment_verification.razorpay_payment_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch payment details: {str(e)}")
    
    # Find appointment by razorpay_order_id
    appointment = db.query(Appointment).filter(
        Appointment.notes.contains(payment_verification.razorpay_order_id)
    ).first()
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found for this payment")
    
    # Calculate commission
    total_amount = razorpay_payment['amount'] / 100  # Convert from paise to rupees
    admin_commission_amount = (total_amount * settings.ADMIN_COMMISSION_PERCENTAGE) / 100
    hospital_payout_amount = total_amount - admin_commission_amount
    
    # Create payment record
    payment = Payment(
        appointment_id=appointment.id,
        transaction_id=payment_verification.razorpay_payment_id,
        razorpay_order_id=payment_verification.razorpay_order_id,
        razorpay_payment_id=payment_verification.razorpay_payment_id,
        razorpay_signature=payment_verification.razorpay_signature,
        total_amount=total_amount,
        admin_commission_percentage=settings.ADMIN_COMMISSION_PERCENTAGE,
        admin_commission_amount=admin_commission_amount,
        hospital_payout_amount=hospital_payout_amount,
        status=PaymentStatus.SUCCESS,
        payment_method="razorpay"
    )
    
    db.add(payment)
    
    # Update appointment payment status
    appointment.payment_status = AppointmentPaymentStatus.PAID
    appointment.status = AppointmentStatus.CONFIRMED
    
    db.commit()
    db.refresh(payment)
    
    return payment

@router.get("/", response_model=List[PaymentResponse])
async def get_payments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    payments = db.query(Payment).offset(skip).limit(limit).all()
    return payments

@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Patients can only see their own payments
    if current_user.role.value == "patient":
        appointment = db.query(Appointment).filter(Appointment.id == payment.appointment_id).first()
        if appointment.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to access this payment")
    
    return payment

@router.get("/appointment/{appointment_id}", response_model=PaymentResponse)
async def get_appointment_payment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Patients can only see their own payments
    if current_user.role.value == "patient" and appointment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this payment")
    
    payment = db.query(Payment).filter(Payment.appointment_id == appointment_id).first()
    
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found for this appointment")
    
    return payment

@router.get("/stats/revenue")
async def get_revenue_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    total_revenue = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).with_entities(
        db.func.sum(Payment.total_amount)
    ).scalar() or 0
    
    admin_commission = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).with_entities(
        db.func.sum(Payment.admin_commission_amount)
    ).scalar() or 0
    
    hospital_payout = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).with_entities(
        db.func.sum(Payment.hospital_payout_amount)
    ).scalar() or 0
    
    total_transactions = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).count()
    
    return {
        "total_revenue": total_revenue,
        "admin_commission": admin_commission,
        "hospital_payout": hospital_payout,
        "total_transactions": total_transactions
    }

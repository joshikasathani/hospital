from typing import Dict, Any
import razorpay
from ..core.config import settings
from ..models.appointment import Appointment
from ..models.payment import Payment, PaymentStatus
from ..core.config import settings

class PaymentService:
    def __init__(self):
        self.client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
    
    def create_order(self, amount: float, receipt: str = None, notes: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a Razorpay payment order"""
        try:
            order_data = {
                'amount': int(amount * 100),  # Convert to paise
                'currency': 'INR',
                'receipt': receipt,
                'notes': notes or {}
            }
            
            order = self.client.order.create(order_data)
            return order
            
        except Exception as e:
            raise Exception(f"Failed to create payment order: {str(e)}")
    
    def verify_payment(self, razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> bool:
        """Verify Razorpay payment signature"""
        try:
            import hashlib
            import hmac
            
            generated_signature = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode('utf-8'),
                f"{razorpay_order_id}|{razorpay_payment_id}".encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(generated_signature, razorpay_signature)
            
        except Exception as e:
            raise Exception(f"Payment verification failed: {str(e)}")
    
    def fetch_payment(self, payment_id: str) -> Dict[str, Any]:
        """Fetch payment details from Razorpay"""
        try:
            payment = self.client.payment.fetch(payment_id)
            return payment
            
        except Exception as e:
            raise Exception(f"Failed to fetch payment details: {str(e)}")
    
    def calculate_commission(self, total_amount: float) -> Dict[str, float]:
        """Calculate admin commission and hospital payout"""
        admin_commission_amount = (total_amount * settings.ADMIN_COMMISSION_PERCENTAGE) / 100
        hospital_payout_amount = total_amount - admin_commission_amount
        
        return {
            "total_amount": total_amount,
            "admin_commission_percentage": settings.ADMIN_COMMISSION_PERCENTAGE,
            "admin_commission_amount": admin_commission_amount,
            "hospital_payout_amount": hospital_payout_amount
        }
    
    def process_refund(self, payment_id: str, amount: float = None) -> Dict[str, Any]:
        """Process refund for a payment"""
        try:
            refund_data = {}
            if amount:
                refund_data['amount'] = int(amount * 100)  # Convert to paise
            
            refund = self.client.payment.refund(payment_id, refund_data)
            return refund
            
        except Exception as e:
            raise Exception(f"Refund processing failed: {str(e)}")

payment_service = PaymentService()

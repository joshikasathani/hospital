from typing import Dict, Any, List
import json
from datetime import datetime

class NotificationService:
    def __init__(self):
        # In production, this would integrate with Firebase Cloud Messaging
        # For now, we'll simulate notification functionality
        pass
    
    def send_appointment_confirmation(self, appointment: Any, user_email: str, user_phone: str) -> Dict[str, Any]:
        """Send appointment confirmation notification"""
        notification = {
            "type": "appointment_confirmation",
            "title": "Appointment Confirmed",
            "message": f"Your appointment at {appointment.hospital.name} on {appointment.appointment_date} has been confirmed.",
            "recipient_email": user_email,
            "recipient_phone": user_phone,
            "data": {
                "appointment_id": appointment.id,
                "hospital_name": appointment.hospital.name,
                "appointment_date": str(appointment.appointment_date),
                "service_name": appointment.service.name
            },
            "sent_at": datetime.utcnow().isoformat()
        }
        
        # In production, send via Firebase FCM
        print(f"Notification sent: {json.dumps(notification, indent=2)}")
        
        return {
            "success": True,
            "notification_id": f"notif_{datetime.utcnow().timestamp()}",
            "message": "Appointment confirmation sent successfully"
        }
    
    def send_payment_confirmation(self, payment: Any, user_email: str) -> Dict[str, Any]:
        """Send payment confirmation notification"""
        notification = {
            "type": "payment_confirmation",
            "title": "Payment Successful",
            "message": f"Payment of ₹{payment.total_amount} for your appointment has been processed successfully.",
            "recipient_email": user_email,
            "data": {
                "payment_id": payment.id,
                "transaction_id": payment.transaction_id,
                "amount": payment.total_amount,
                "hospital_name": payment.appointment.hospital.name
            },
            "sent_at": datetime.utcnow().isoformat()
        }
        
        # In production, send via Firebase FCM
        print(f"Notification sent: {json.dumps(notification, indent=2)}")
        
        return {
            "success": True,
            "notification_id": f"notif_{datetime.utcnow().timestamp()}",
            "message": "Payment confirmation sent successfully"
        }
    
    def send_appointment_reminder(self, appointment: Any, user_email: str, user_phone: str) -> Dict[str, Any]:
        """Send appointment reminder notification"""
        notification = {
            "type": "appointment_reminder",
            "title": "Appointment Reminder",
            "message": f"Reminder: You have an appointment at {appointment.hospital.name} tomorrow at {appointment.appointment_date}.",
            "recipient_email": user_email,
            "recipient_phone": user_phone,
            "data": {
                "appointment_id": appointment.id,
                "hospital_name": appointment.hospital.name,
                "appointment_date": str(appointment.appointment_date),
                "hospital_address": appointment.hospital.address
            },
            "sent_at": datetime.utcnow().isoformat()
        }
        
        # In production, send via Firebase FCM
        print(f"Notification sent: {json.dumps(notification, indent=2)}")
        
        return {
            "success": True,
            "notification_id": f"notif_{datetime.utcnow().timestamp()}",
            "message": "Appointment reminder sent successfully"
        }
    
    def send_admin_notification(self, message: str, data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Send notification to admin"""
        notification = {
            "type": "admin_notification",
            "title": "Admin Notification",
            "message": message,
            "recipient": "admin",
            "data": data or {},
            "sent_at": datetime.utcnow().isoformat()
        }
        
        # In production, send via Firebase FCM to admin devices
        print(f"Admin notification sent: {json.dumps(notification, indent=2)}")
        
        return {
            "success": True,
            "notification_id": f"admin_notif_{datetime.utcnow().timestamp()}",
            "message": "Admin notification sent successfully"
        }

notification_service = NotificationService()

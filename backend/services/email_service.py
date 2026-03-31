"""
Email Service for AI IT Service Desk
Supports multiple email backends: SMTP, SendGrid, AWS SES
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, List, Dict
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailService:
    """Unified email service supporting multiple backends"""
    
    def __init__(self):
        self.enabled = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
        self.backend = os.getenv("EMAIL_BACKEND", "smtp").lower()
        
        if not self.enabled:
            logger.info("Email service is disabled")
            return
        
        # SMTP Configuration
        if self.backend == "smtp":
            self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
            self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
            self.smtp_user = os.getenv("SMTP_USER")
            self.smtp_password = os.getenv("SMTP_PASSWORD")
            self.from_email = os.getenv("SMTP_FROM_EMAIL", self.smtp_user)
            self.from_name = os.getenv("SMTP_FROM_NAME", "AI IT Service Desk")
            
            if not self.smtp_user or not self.smtp_password:
                logger.warning("SMTP credentials not configured")
                self.enabled = False
        
        # SendGrid Configuration
        elif self.backend == "sendgrid":
            self.sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
            self.from_email = os.getenv("SENDGRID_FROM_EMAIL")
            self.from_name = os.getenv("SENDGRID_FROM_NAME", "AI IT Service Desk")
            
            if not self.sendgrid_api_key:
                logger.warning("SendGrid API key not configured")
                self.enabled = False
        
        # AWS SES Configuration
        elif self.backend == "ses":
            self.aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
            self.aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
            self.aws_region = os.getenv("AWS_REGION", "us-east-1")
            self.from_email = os.getenv("SES_FROM_EMAIL")
            self.from_name = os.getenv("SES_FROM_NAME", "AI IT Service Desk")
            
            if not self.aws_access_key or not self.aws_secret_key:
                logger.warning("AWS SES credentials not configured")
                self.enabled = False
        
        # Notification settings
        self.notify_on_create = os.getenv("NOTIFY_ON_CREATE", "true").lower() == "true"
        self.notify_on_status_change = os.getenv("NOTIFY_ON_STATUS_CHANGE", "true").lower() == "true"
        self.notify_on_resolution = os.getenv("NOTIFY_ON_RESOLUTION", "true").lower() == "true"
        self.notify_on_escalation = os.getenv("NOTIFY_ON_ESCALATION", "true").lower() == "true"
        
        logger.info(f"Email service initialized with backend: {self.backend}")
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[Dict]] = None
    ) -> bool:
        """
        Send email using configured backend
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text body
            html_body: HTML body (optional)
            attachments: List of attachments (optional)
        
        Returns:
            bool: True if sent successfully, False otherwise
        """
        if not self.enabled:
            logger.info(f"Email disabled - Would send to {to_email}: {subject}")
            return False
        
        try:
            if self.backend == "smtp":
                return self._send_smtp(to_email, subject, body, html_body, attachments)
            elif self.backend == "sendgrid":
                return self._send_sendgrid(to_email, subject, body, html_body, attachments)
            elif self.backend == "ses":
                return self._send_ses(to_email, subject, body, html_body, attachments)
            else:
                logger.error(f"Unknown email backend: {self.backend}")
                return False
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    def _send_smtp(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[Dict]] = None
    ) -> bool:
        """Send email via SMTP"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            msg['Date'] = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S +0000')
            
            # Add plain text body
            msg.attach(MIMEText(body, 'plain'))
            
            # Add HTML body if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Add attachments if provided
            if attachments:
                for attachment in attachments:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment['content'])
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f"attachment; filename= {attachment['filename']}"
                    )
                    msg.attach(part)
            
            # Connect and send
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"SMTP error: {str(e)}")
            return False
    
    def _send_sendgrid(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[Dict]] = None
    ) -> bool:
        """Send email via SendGrid API"""
        try:
            import requests
            
            url = "https://api.sendgrid.com/v3/mail/send"
            headers = {
                "Authorization": f"Bearer {self.sendgrid_api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "personalizations": [{
                    "to": [{"email": to_email}],
                    "subject": subject
                }],
                "from": {
                    "email": self.from_email,
                    "name": self.from_name
                },
                "content": [
                    {"type": "text/plain", "value": body}
                ]
            }
            
            # Add HTML content if provided
            if html_body:
                data["content"].append({"type": "text/html", "value": html_body})
            
            # Add attachments if provided
            if attachments:
                data["attachments"] = []
                for attachment in attachments:
                    import base64
                    content_b64 = base64.b64encode(attachment['content']).decode()
                    data["attachments"].append({
                        "content": content_b64,
                        "filename": attachment['filename'],
                        "type": attachment.get('mimetype', 'application/octet-stream')
                    })
            
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code == 202:
                logger.info(f"Email sent successfully to {to_email} via SendGrid")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"SendGrid error: {str(e)}")
            return False
    
    def _send_ses(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[Dict]] = None
    ) -> bool:
        """Send email via AWS SES"""
        try:
            import boto3
            
            client = boto3.client(
                'ses',
                aws_access_key_id=self.aws_access_key,
                aws_secret_access_key=self.aws_secret_key,
                region_name=self.aws_region
            )
            
            message = {
                'Subject': {'Data': subject},
                'Body': {'Text': {'Data': body}}
            }
            
            if html_body:
                message['Body']['Html'] = {'Data': html_body}
            
            response = client.send_email(
                Source=f"{self.from_name} <{self.from_email}>",
                Destination={'ToAddresses': [to_email]},
                Message=message
            )
            
            logger.info(f"Email sent successfully to {to_email} via AWS SES")
            return True
            
        except Exception as e:
            logger.error(f"AWS SES error: {str(e)}")
            return False
    
    # Notification methods
    
    def send_ticket_created_notification(self, ticket_data: Dict, user_email: str) -> bool:
        """Send notification when ticket is created"""
        if not self.notify_on_create:
            return False
        
        subject = f"Ticket #{ticket_data['id']} Created - {ticket_data['category']}"
        
        body = f"""Hello {ticket_data.get('user_name', 'User')},

Your support ticket has been created successfully!

Ticket ID: {ticket_data['id']}
Category: {ticket_data['category']}
Priority: {ticket_data.get('priority', 'Medium')}
Status: {ticket_data['status']}

Description:
{ticket_data['description']}

AI Analysis:
{ticket_data.get('ai_response', 'Processing...')}

You can track your ticket in the dashboard.

Best regards,
AI IT Service Desk Team
"""
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }}
        .content {{ background: #f9fafb; padding: 20px; border-radius: 0 0 8px 8px; }}
        .ticket-info {{ background: white; padding: 15px; border-radius: 8px; margin: 15px 0; }}
        .label {{ font-weight: bold; color: #667eea; }}
        .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>🎫 Ticket Created Successfully</h2>
        </div>
        <div class="content">
            <p>Hello {ticket_data.get('user_name', 'User')},</p>
            <p>Your support ticket has been created and our AI is analyzing it!</p>
            
            <div class="ticket-info">
                <p><span class="label">Ticket ID:</span> #{ticket_data['id']}</p>
                <p><span class="label">Category:</span> {ticket_data['category']}</p>
                <p><span class="label">Priority:</span> {ticket_data.get('priority', 'Medium')}</p>
                <p><span class="label">Status:</span> {ticket_data['status']}</p>
            </div>
            
            <div class="ticket-info">
                <p><span class="label">Description:</span></p>
                <p>{ticket_data['description']}</p>
            </div>
            
            <div class="ticket-info">
                <p><span class="label">AI Analysis:</span></p>
                <p>{ticket_data.get('ai_response', 'Processing...')}</p>
            </div>
            
            <p>You can track your ticket in the dashboard.</p>
        </div>
        <div class="footer">
            <p>AI IT Service Desk - Powered by Advanced AI</p>
        </div>
    </div>
</body>
</html>
"""
        
        return self.send_email(user_email, subject, body, html_body)
    
    def send_status_update_notification(self, ticket_data: Dict, user_email: str, old_status: str) -> bool:
        """Send notification when ticket status changes"""
        if not self.notify_on_status_change:
            return False
        
        subject = f"Ticket #{ticket_data['id']} Status Updated"
        
        body = f"""Hello {ticket_data.get('user_name', 'User')},

Your ticket status has been updated.

Ticket ID: {ticket_data['id']}
Previous Status: {old_status}
New Status: {ticket_data['status']}

{ticket_data.get('update_message', 'Your ticket is being processed.')}

You can view your ticket in the dashboard.

Best regards,
AI IT Service Desk Team
"""
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }}
        .content {{ background: #f9fafb; padding: 20px; border-radius: 0 0 8px 8px; }}
        .status-change {{ background: white; padding: 15px; border-radius: 8px; margin: 15px 0; text-align: center; }}
        .old-status {{ color: #ef4444; text-decoration: line-through; }}
        .new-status {{ color: #10b981; font-weight: bold; font-size: 18px; }}
        .arrow {{ color: #667eea; font-size: 24px; margin: 0 10px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>📊 Ticket Status Updated</h2>
        </div>
        <div class="content">
            <p>Hello {ticket_data.get('user_name', 'User')},</p>
            <p>Your ticket status has been updated:</p>
            
            <div class="status-change">
                <span class="old-status">{old_status}</span>
                <span class="arrow">→</span>
                <span class="new-status">{ticket_data['status']}</span>
            </div>
            
            <p><strong>Ticket ID:</strong> #{ticket_data['id']}</p>
            <p>{ticket_data.get('update_message', 'Your ticket is being processed.')}</p>
        </div>
    </div>
</body>
</html>
"""
        
        return self.send_email(user_email, subject, body, html_body)
    
    def send_resolution_notification(self, ticket_data: Dict, user_email: str) -> bool:
        """Send notification when ticket is resolved"""
        if not self.notify_on_resolution:
            return False
        
        subject = f"Ticket #{ticket_data['id']} Resolved ✅"
        
        body = f"""Hello {ticket_data.get('user_name', 'User')},

Great news! Your ticket has been resolved.

Ticket ID: {ticket_data['id']}
Category: {ticket_data['category']}

Resolution:
{ticket_data.get('resolution', ticket_data.get('ai_response', 'Issue resolved.'))}

If you're satisfied with the resolution, no action is needed.
If you need further assistance, please create a new ticket.

Best regards,
AI IT Service Desk Team
"""
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }}
        .content {{ background: #f9fafb; padding: 20px; border-radius: 0 0 8px 8px; }}
        .resolution {{ background: white; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #10b981; }}
        .success-icon {{ font-size: 48px; text-align: center; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>✅ Ticket Resolved</h2>
        </div>
        <div class="content">
            <div class="success-icon">🎉</div>
            <p>Hello {ticket_data.get('user_name', 'User')},</p>
            <p>Great news! Your ticket has been resolved.</p>
            
            <p><strong>Ticket ID:</strong> #{ticket_data['id']}</p>
            <p><strong>Category:</strong> {ticket_data['category']}</p>
            
            <div class="resolution">
                <p><strong>Resolution:</strong></p>
                <p>{ticket_data.get('resolution', ticket_data.get('ai_response', 'Issue resolved.'))}</p>
            </div>
            
            <p>If you're satisfied with the resolution, no action is needed.</p>
            <p>If you need further assistance, please create a new ticket.</p>
        </div>
    </div>
</body>
</html>
"""
        
        return self.send_email(user_email, subject, body, html_body)
    
    def send_escalation_notification(self, ticket_data: Dict, admin_email: str) -> bool:
        """Send notification when ticket is escalated"""
        if not self.notify_on_escalation:
            return False
        
        subject = f"🚨 Ticket #{ticket_data['id']} Escalated - Requires Attention"
        
        body = f"""ESCALATION ALERT

A ticket has been escalated and requires immediate attention.

Ticket ID: {ticket_data['id']}
Category: {ticket_data['category']}
Priority: {ticket_data.get('priority', 'High')}
User: {ticket_data.get('user_name', 'Unknown')}

Description:
{ticket_data['description']}

Escalation Reason:
{ticket_data.get('escalation_reason', 'Requires human intervention')}

Please review and take action immediately.

AI IT Service Desk
"""
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }}
        .content {{ background: #fef2f2; padding: 20px; border-radius: 0 0 8px 8px; }}
        .alert {{ background: white; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #ef4444; }}
        .urgent {{ color: #ef4444; font-weight: bold; font-size: 18px; text-align: center; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>🚨 ESCALATION ALERT</h2>
        </div>
        <div class="content">
            <p class="urgent">REQUIRES IMMEDIATE ATTENTION</p>
            
            <div class="alert">
                <p><strong>Ticket ID:</strong> #{ticket_data['id']}</p>
                <p><strong>Category:</strong> {ticket_data['category']}</p>
                <p><strong>Priority:</strong> {ticket_data.get('priority', 'High')}</p>
                <p><strong>User:</strong> {ticket_data.get('user_name', 'Unknown')}</p>
            </div>
            
            <div class="alert">
                <p><strong>Description:</strong></p>
                <p>{ticket_data['description']}</p>
            </div>
            
            <div class="alert">
                <p><strong>Escalation Reason:</strong></p>
                <p>{ticket_data.get('escalation_reason', 'Requires human intervention')}</p>
            </div>
            
            <p>Please review and take action immediately.</p>
        </div>
    </div>
</body>
</html>
"""
        
        return self.send_email(admin_email, subject, body, html_body)


# Global email service instance
email_service = EmailService()

# Made with Bob

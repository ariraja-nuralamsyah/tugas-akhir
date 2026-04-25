"""
Email Sender Utility
Handles sending emails with professional templates
"""

from flask_mail import Mail, Message
from flask import current_app

# Mail instance (will be initialized in app.py)
mail = Mail()

def send_otp_email(email, name, otp_code):
    """
    Send OTP email to user
    
    Args:
        email: Recipient email address
        name: Recipient name
        otp_code: 6-digit OTP code
        
    Raises:
        Exception: If email sending fails
    """
    try:
        msg = Message(
            subject='Kode OTP untuk Ganti Password - UMKM Finance',
            recipients=[email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        # Professional HTML template
        msg.html = f"""
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kode OTP</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 20px 0;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600;">
                                🔐 Kode OTP Anda
                            </h1>
                        </td>
                    </tr>
                    
                    <!-- Content -->
                    <tr>
                        <td style="padding: 40px 30px;">
                            <p style="color: #333333; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                                Halo <strong>{name}</strong>,
                            </p>
                            
                            <p style="color: #666666; font-size: 15px; line-height: 1.6; margin: 0 0 30px 0;">
                                Anda telah meminta untuk mengganti password akun Anda. Gunakan kode OTP berikut untuk melanjutkan:
                            </p>
                            
                            <!-- OTP Code Box -->
                            <table width="100%" cellpadding="0" cellspacing="0" style="margin: 0 0 30px 0;">
                                <tr>
                                    <td align="center">
                                        <div style="background-color: #f8f9fa; border: 2px dashed #667eea; border-radius: 8px; padding: 25px; display: inline-block;">
                                            <p style="color: #999999; font-size: 12px; margin: 0 0 10px 0; text-transform: uppercase; letter-spacing: 1px;">
                                                Kode OTP Anda
                                            </p>
                                            <p style="color: #667eea; font-size: 36px; font-weight: bold; margin: 0; letter-spacing: 8px; font-family: 'Courier New', monospace;">
                                                {otp_code}
                                            </p>
                                        </div>
                                    </td>
                                </tr>
                            </table>
                            
                            <!-- Important Info -->
                            <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 0 0 25px 0; border-radius: 4px;">
                                <tr>
                                    <td>
                                        <p style="color: #856404; font-size: 14px; margin: 0; line-height: 1.5;">
                                            ⚠️ <strong>Penting:</strong>
                                        </p>
                                        <ul style="color: #856404; font-size: 14px; margin: 10px 0 0 0; padding-left: 20px; line-height: 1.6;">
                                            <li>Kode ini berlaku selama <strong>5 menit</strong></li>
                                            <li>Maksimal <strong>3 kali percobaan</strong></li>
                                            <li>Jangan bagikan kode ini kepada siapapun</li>
                                        </ul>
                                    </td>
                                </tr>
                            </table>
                            
                            <p style="color: #666666; font-size: 14px; line-height: 1.6; margin: 0;">
                                Jika Anda tidak meminta kode ini, abaikan email ini dan pastikan akun Anda aman.
                            </p>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="background-color: #f8f9fa; padding: 25px 30px; border-radius: 0 0 8px 8px; border-top: 1px solid #e9ecef;">
                            <p style="color: #999999; font-size: 13px; margin: 0 0 10px 0; text-align: center;">
                                Email ini dikirim secara otomatis, mohon tidak membalas.
                            </p>
                            <p style="color: #999999; font-size: 13px; margin: 0; text-align: center;">
                                © 2025 UMKM Financial Companion. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        # Plain text fallback
        msg.body = f"""
Halo {name},

Kode OTP Anda untuk mengganti password adalah:

{otp_code}

Kode ini berlaku selama 5 menit.
Maksimal 3 kali percobaan.

Jika Anda tidak meminta kode ini, abaikan email ini.

Terima kasih,
UMKM Financial Companion
        """
        
        mail.send(msg)
        
    except Exception as e:
        raise Exception(f"Gagal mengirim email: {str(e)}")

def send_password_changed_notification(email, name):
    """
    Send notification email after password is successfully changed
    
    Args:
        email: Recipient email address
        name: Recipient name
    """
    try:
        msg = Message(
            subject='Password Berhasil Diubah - UMKM Finance',
            recipients=[email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.html = f"""
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Password Berhasil Diubah</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 20px 0;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600;">
                                ✅ Password Berhasil Diubah
                            </h1>
                        </td>
                    </tr>
                    
                    <!-- Content -->
                    <tr>
                        <td style="padding: 40px 30px;">
                            <p style="color: #333333; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                                Halo <strong>{name}</strong>,
                            </p>
                            
                            <p style="color: #666666; font-size: 15px; line-height: 1.6; margin: 0 0 25px 0;">
                                Password akun Anda telah berhasil diubah. Anda sekarang dapat login menggunakan password baru Anda.
                            </p>
                            
                            <!-- Security Notice -->
                            <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #d1ecf1; border-left: 4px solid #17a2b8; padding: 15px; margin: 0 0 25px 0; border-radius: 4px;">
                                <tr>
                                    <td>
                                        <p style="color: #0c5460; font-size: 14px; margin: 0; line-height: 1.6;">
                                            🔒 <strong>Keamanan Akun:</strong><br>
                                            Jika Anda tidak melakukan perubahan ini, segera hubungi tim support kami.
                                        </p>
                                    </td>
                                </tr>
                            </table>
                            
                            <p style="color: #666666; font-size: 14px; line-height: 1.6; margin: 0;">
                                Terima kasih telah menggunakan UMKM Financial Companion.
                            </p>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="background-color: #f8f9fa; padding: 25px 30px; border-radius: 0 0 8px 8px; border-top: 1px solid #e9ecef;">
                            <p style="color: #999999; font-size: 13px; margin: 0 0 10px 0; text-align: center;">
                                Email ini dikirim secara otomatis, mohon tidak membalas.
                            </p>
                            <p style="color: #999999; font-size: 13px; margin: 0; text-align: center;">
                                © 2025 UMKM Financial Companion. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        msg.body = f"""
Halo {name},

Password akun Anda telah berhasil diubah.

Jika Anda tidak melakukan perubahan ini, segera hubungi tim support kami.

Terima kasih,
UMKM Financial Companion
        """
        
        mail.send(msg)
        
    except Exception as e:
        # Don't raise exception for notification email
        print(f"Warning: Failed to send password changed notification: {str(e)}")

def send_user_approved_email(email, name, merchant_name, role):
    """
    Send notification email when user is approved
    
    Args:
        email: User email
        name: User name
        merchant_name: Merchant name
        role: Assigned role
    """
    try:
        msg = Message(
            subject=f'Akun Anda Telah Diaktifkan - {merchant_name}',
            recipients=[email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        role_display = {
            'admin_merchant': 'Admin Merchant',
            'accountant_merchant': 'Akuntan Merchant'
        }.get(role, role)
        
        msg.html = f"""
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Akun Diaktifkan</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 20px 0;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <tr>
                        <td style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600;">
                                ✅ Akun Anda Telah Diaktifkan!
                            </h1>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 40px 30px;">
                            <p style="color: #333333; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                                Halo <strong>{name}</strong>,
                            </p>
                            <p style="color: #666666; font-size: 15px; line-height: 1.6; margin: 0 0 25px 0;">
                                Selamat! Akun Anda untuk <strong>{merchant_name}</strong> telah diaktifkan oleh admin.
                            </p>
                            <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #e8f5e9; border-left: 4px solid #4caf50; padding: 15px; margin: 0 0 25px 0; border-radius: 4px;">
                                <tr>
                                    <td>
                                        <p style="color: #2e7d32; font-size: 14px; margin: 0 0 10px 0;">
                                            <strong>Detail Akun:</strong>
                                        </p>
                                        <p style="color: #2e7d32; font-size: 14px; margin: 0; line-height: 1.8;">
                                            📧 Email: <strong>{email}</strong><br>
                                            👤 Role: <strong>{role_display}</strong><br>
                                            🏢 Merchant: <strong>{merchant_name}</strong>
                                        </p>
                                    </td>
                                </tr>
                            </table>
                            <p style="color: #666666; font-size: 15px; line-height: 1.6; margin: 0 0 20px 0;">
                                Anda sekarang dapat login ke sistem menggunakan email dan password yang telah Anda daftarkan.
                            </p>
                            <table width="100%" cellpadding="0" cellspacing="0">
                                <tr>
                                    <td align="center" style="padding: 20px 0;">
                                        <a href="http://localhost:5173/login" style="background-color: #4caf50; color: #ffffff; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: 600; display: inline-block;">
                                            Login Sekarang
                                        </a>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                    <tr>
                        <td style="background-color: #f8f9fa; padding: 25px 30px; border-radius: 0 0 8px 8px; border-top: 1px solid #e9ecef;">
                            <p style="color: #999999; font-size: 13px; margin: 0 0 10px 0; text-align: center;">
                                Email ini dikirim secara otomatis, mohon tidak membalas.
                            </p>
                            <p style="color: #999999; font-size: 13px; margin: 0; text-align: center;">
                                © 2025 UMKM Financial Companion. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        msg.body = f"""
Halo {name},

Selamat! Akun Anda untuk {merchant_name} telah diaktifkan.

Detail Akun:
- Email: {email}
- Role: {role_display}
- Merchant: {merchant_name}

Anda sekarang dapat login ke sistem.

Terima kasih,
UMKM Financial Companion
        """
        
        mail.send(msg)
        print(f"✓ User approved email sent to {email}")
        
    except Exception as e:
        print(f"Warning: Failed to send user approved email: {str(e)}")

def send_user_rejected_email(email, name, merchant_name, reason=None):
    """
    Send notification email when user is rejected
    
    Args:
        email: User email
        name: User name
        merchant_name: Merchant name
        reason: Rejection reason (optional)
    """
    try:
        msg = Message(
            subject=f'Permohonan Akun Ditolak - {merchant_name}',
            recipients=[email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.html = f"""
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Permohonan Ditolak</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 20px 0;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <tr>
                        <td style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600;">
                                ❌ Permohonan Akun Ditolak
                            </h1>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 40px 30px;">
                            <p style="color: #333333; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                                Halo <strong>{name}</strong>,
                            </p>
                            <p style="color: #666666; font-size: 15px; line-height: 1.6; margin: 0 0 25px 0;">
                                Mohon maaf, permohonan akun Anda untuk <strong>{merchant_name}</strong> telah ditolak oleh admin.
                            </p>
                            {f'''
                            <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #ffebee; border-left: 4px solid #f44336; padding: 15px; margin: 0 0 25px 0; border-radius: 4px;">
                                <tr>
                                    <td>
                                        <p style="color: #c62828; font-size: 14px; margin: 0 0 10px 0;">
                                            <strong>Alasan Penolakan:</strong>
                                        </p>
                                        <p style="color: #c62828; font-size: 14px; margin: 0; line-height: 1.6;">
                                            {reason}
                                        </p>
                                    </td>
                                </tr>
                            </table>
                            ''' if reason else ''}
                            <p style="color: #666666; font-size: 15px; line-height: 1.6; margin: 0;">
                                Jika Anda memiliki pertanyaan, silakan hubungi admin merchant <strong>{merchant_name}</strong>.
                            </p>
                        </td>
                    </tr>
                    <tr>
                        <td style="background-color: #f8f9fa; padding: 25px 30px; border-radius: 0 0 8px 8px; border-top: 1px solid #e9ecef;">
                            <p style="color: #999999; font-size: 13px; margin: 0 0 10px 0; text-align: center;">
                                Email ini dikirim secara otomatis, mohon tidak membalas.
                            </p>
                            <p style="color: #999999; font-size: 13px; margin: 0; text-align: center;">
                                © 2025 UMKM Financial Companion. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        msg.body = f"""
Halo {name},

Mohon maaf, permohonan akun Anda untuk {merchant_name} telah ditolak.

{f'Alasan: {reason}' if reason else ''}

Jika Anda memiliki pertanyaan, silakan hubungi admin merchant.

Terima kasih,
UMKM Financial Companion
        """
        
        mail.send(msg)
        print(f"✓ User rejected email sent to {email}")
        
    except Exception as e:
        print(f"Warning: Failed to send user rejected email: {str(e)}")

import io
import base64
import qrcode

def generate_health_qr_base64(health_id, host_url='http://127.0.0.1:5000'):
    """
    Generates a QR code image as a base64 encoded string.
    Contains ONLY a secure emergency URL for the worker's Digital Health ID.
    Example payload: http://127.0.0.1:5000/emergency/scan/KL-MW-10245
    """
    target_url = f"{host_url.rstrip('/')}/emergency/scan/{health_id}"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=3,
    )
    qr.add_data(target_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#0d5c75", back_color="white")
    
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    
    img_str = base64.b64encode(buf.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{img_str}"

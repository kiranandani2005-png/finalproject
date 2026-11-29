"""
SMART AGRICULTURE - Razorpay Payment Gateway Integration Service
Complies with RBI Guidelines, PCI-DSS Data Handling Norms & Consumer Protection Rules 2020.
Utilizes the official Razorpay Python SDK with cryptographic signature verification.
"""

import hmac
import hashlib
import json
import logging
from typing import Dict, Any, Optional

import razorpay
import config

logger = logging.getLogger(__name__)


def is_configured() -> bool:
    """Return True only if valid Razorpay Key ID and Secret are loaded from environment."""
    key_id = (config.RAZORPAY_KEY_ID or "").strip()
    secret = (config.RAZORPAY_KEY_SECRET or "").strip()
    return bool(key_id and secret and len(key_id) > 8 and len(secret) > 8)

is_razorpay_configured = is_configured


def get_client() -> Optional[razorpay.Client]:
    """Initialize and return the official Razorpay client."""
    if not is_configured():
        return None
    try:
        return razorpay.Client(auth=(config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET))
    except Exception as e:
        logger.error(f"Failed to initialize Razorpay Client: {e}")
        return None


def get_gateway_status() -> Dict[str, Any]:
    """
    Publicly safe inspection of the payment gateway configuration status.
    Never exposes RAZORPAY_KEY_SECRET or RAZORPAY_WEBHOOK_SECRET.
    """
    configured = is_configured()
    key_id = (config.RAZORPAY_KEY_ID or "").strip()
    webhook_secret = (config.RAZORPAY_WEBHOOK_SECRET or "").strip()

    mode = "unconfigured"
    if configured:
        mode = "test" if key_id.startswith("rzp_test_") else "live" if key_id.startswith("rzp_live_") else "custom"

    missing = []
    if not key_id:
        missing.append("RAZORPAY_KEY_ID is missing in backend/.env")
    elif not (key_id.startswith("rzp_test_") or key_id.startswith("rzp_live_")):
        missing.append("RAZORPAY_KEY_ID format should start with 'rzp_test_' or 'rzp_live_'")

    if not config.RAZORPAY_KEY_SECRET:
        missing.append("RAZORPAY_KEY_SECRET is missing in backend/.env")

    if not webhook_secret:
        missing.append("RAZORPAY_WEBHOOK_SECRET is not configured for asynchronous event notifications")

    return {
        "is_configured": configured,
        "configured": configured,
        "mode": mode,
        "key_id": key_id if configured else None,
        "currency": config.RAZORPAY_CURRENCY or "INR",
        "merchant_name": config.RAZORPAY_MERCHANT_NAME or "Smart Agriculture Marketplace",
        "supported_methods": {
            "cod": True,
            "card": configured,
            "netbanking": configured,
            "upi": configured,
            "upi_qr": configured
        },
        "webhook_enabled": bool(webhook_secret),
        "missing": missing,
        "missing_requirements": missing
    }


def create_order(amount: int = None, amount_paise: int = None, currency: str = "INR", receipt: str = None, notes: Dict[str, str] = None, **kwargs) -> Dict[str, Any]:
    """
    Create an authenticated order with Razorpay using verified amount in paise.
    Returns {"success": bool, "order": dict or None, "error": str or None}.
    """
    paise = amount_paise if amount_paise is not None else amount
    if paise is None or paise <= 0:
        return {"success": False, "order": None, "error": "Payable amount must be greater than zero."}

    client = get_client()
    if not client:
        return {"success": False, "order": None, "error": "Razorpay payment gateway is not configured on the server."}

    payload = {
        "amount": int(paise),
        "currency": currency or config.RAZORPAY_CURRENCY or "INR",
        "receipt": str(receipt or "ORD-MARKETPLACE"),
        "notes": notes or {}
    }

    try:
        rz_order = client.order.create(data=payload)
        return {"success": True, "order": rz_order, "error": None}
    except razorpay.errors.BadRequestError as e:
        logger.error(f"Razorpay Bad Request Error creating order: {e}")
        return {"success": False, "order": None, "error": f"Payment gateway rejected order parameters: {str(e)}"}
    except razorpay.errors.GatewayError as e:
        logger.error(f"Razorpay Gateway Error: {e}")
        return {"success": False, "order": None, "error": f"Razorpay payment server gateway error: {str(e)}"}
    except Exception as e:
        logger.error(f"Unexpected error creating Razorpay order: {e}")
        return {"success": False, "order": None, "error": f"Failed to communicate with Razorpay: {str(e)}"}

create_razorpay_order = create_order


def create_upi_qr(order_number: str = None, order_id: str = None, amount: int = None, amount_paise: int = None, receipt: str = None, description: str = None, notes: Dict[str, str] = None, **kwargs) -> Dict[str, Any]:
    """
    Attempt to generate an official single-use Razorpay UPI QR Code for the exact order amount.
    Returns {"success": bool, "qr_id": str, "image_url": str, "error": str or None}.
    """
    client = get_client()
    if not client:
        return {"success": False, "qr_id": None, "image_url": None, "error": "Payment gateway is not configured."}

    paise = amount_paise if amount_paise is not None else amount
    ref = order_number or receipt or order_id or "ORDER"

    qr_payload = {
        "type": "upi_qr",
        "name": f"Smart Agriculture - #{ref}",
        "usage": "single_use",
        "fixed_amount": True,
        "payment_amount": int(paise) if paise else 0,
        "description": description or f"Farmgate input order #{ref}",
        "notes": notes or {}
    }

    try:
        qr_obj = client.qrcode.create(data=qr_payload)
        return {
            "success": True,
            "qr_id": qr_obj.get("id"),
            "image_url": qr_obj.get("image_url"),
            "qr_data": qr_obj,
            "error": None
        }
    except Exception as e:
        logger.info(f"Direct QR Code API unavailable or not enabled on account, continuing without standalone QR: {e}")
        return {"success": False, "qr_id": None, "image_url": None, "error": str(e)}


def verify_payment_signature(razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str, secret_override: Optional[str] = None) -> Dict[str, Any]:
    """
    Cryptographically verify Razorpay payment signature via HMAC-SHA256.
    Returns {"valid": bool, "error": str or None}.
    """
    if not is_configured() and not secret_override:
        return {"valid": False, "error": "Payment gateway credentials missing on server."}

    if not razorpay_order_id or not razorpay_payment_id or not razorpay_signature:
        return {"valid": False, "error": "Missing mandatory signature verification tokens."}

    effective_secret = secret_override or config.RAZORPAY_KEY_SECRET

    if not secret_override:
        client = get_client()
        params = {
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature
        }

        if client:
            try:
                client.utility.verify_payment_signature(params)
                return {"valid": True, "error": None}
            except razorpay.errors.SignatureVerificationError:
                return {"valid": False, "error": "Cryptographic signature mismatch. Payment verification failed."}
            except Exception as e:
                logger.warning(f"SDK signature verify threw exception, verifying via direct HMAC: {e}")

    # Fallback direct HMAC-SHA256 check
    try:
        secret_bytes = (effective_secret or "").encode("utf-8")
        body = f"{razorpay_order_id}|{razorpay_payment_id}".encode("utf-8")
        computed_sig = hmac.new(secret_bytes, body, hashlib.sha256).hexdigest()
        if hmac.compare_digest(computed_sig, razorpay_signature):
            return {"valid": True, "error": None}
        return {"valid": False, "error": "Payment verification signature mismatch."}
    except Exception as e:
        return {"valid": False, "error": f"Signature calculation error: {str(e)}"}


def verify_webhook_signature(body_bytes: bytes, signature: str) -> Dict[str, Any]:
    """
    Cryptographically verify Razorpay webhook signature using RAZORPAY_WEBHOOK_SECRET.
    Returns {"valid": bool, "error": str or None}.
    """
    webhook_secret = (config.RAZORPAY_WEBHOOK_SECRET or "").strip()
    if not webhook_secret:
        return {"valid": False, "error": "Webhook secret is not configured on the server."}

    if not signature:
        return {"valid": False, "error": "Missing X-Razorpay-Signature header."}

    client = get_client()
    body_str = body_bytes.decode("utf-8") if isinstance(body_bytes, bytes) else str(body_bytes)

    if client:
        try:
            client.utility.verify_webhook_signature(body_str, signature, webhook_secret)
            return {"valid": True, "error": None}
        except razorpay.errors.SignatureVerificationError:
            return {"valid": False, "error": "Webhook signature verification failed."}
        except Exception as e:
            logger.warning(f"SDK webhook verify threw exception: {e}")

    # Fallback direct HMAC-SHA256
    try:
        expected = hmac.new(webhook_secret.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
        if hmac.compare_digest(expected, signature):
            return {"valid": True, "error": None}
        return {"valid": False, "error": "Webhook signature mismatch."}
    except Exception as e:
        return {"valid": False, "error": f"Webhook validation error: {str(e)}"}


def fetch_payment_details(razorpay_payment_id: str) -> Dict[str, Any]:
    """Fetch live payment status and metadata directly from Razorpay."""
    client = get_client()
    if not client:
        return {"success": False, "payment": None, "error": "Payment gateway is not configured."}
    try:
        p = client.payment.fetch(razorpay_payment_id)
        return {"success": True, "payment": p, "error": None}
    except Exception as e:
        logger.error(f"Failed to fetch payment details from Razorpay: {e}")
        return {"success": False, "payment": None, "error": str(e)}

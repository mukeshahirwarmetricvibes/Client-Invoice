"""
Helper utilities - Reference ID generation, token generation, etc.
"""

import secrets
import string
from datetime import datetime


def generate_reference_id() -> str:
    """
    Generate a unique reference ID for invoices.
    Format: INV-YYYYMMDD-XXXXX (e.g., INV-20260706-A3K9F)
    """
    date_part = datetime.now().strftime("%Y%m%d")
    random_part = ''.join(
        secrets.choice(string.ascii_uppercase + string.digits) for _ in range(5)
    )
    return f"INV-{date_part}-{random_part}"


def generate_secure_token() -> str:
    """Generate a cryptographically secure token for client links."""
    return secrets.token_urlsafe(32)


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"

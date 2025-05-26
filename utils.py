import random
import string
import uuid
from datetime import datetime

def generate_application_id(prefix):
    """Generate a unique application ID with the given prefix."""
    timestamp = datetime.utcnow().strftime('%Y%m%d%H%M')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"{prefix}{timestamp}{random_str}"

def generate_license_number(license_type):
    """Generate a unique license number based on the license type."""
    prefix = "LL" if license_type == "Learning" else "DL"
    state_code = "DL"  # Delhi state code
    rto_code = "01"    # Sample RTO code
    
    # Year of issue (last 2 digits)
    year = datetime.utcnow().strftime('%y')
    
    # Random 7 digit number
    random_num = ''.join(random.choices(string.digits, k=7))
    
    return f"{prefix}-{state_code}{rto_code}{year}{random_num}"

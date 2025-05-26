from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    mobile = db.Column(db.String(15), nullable=False)
    address = db.Column(db.String(256), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    city = db.Column(db.String(64), nullable=False)
    state = db.Column(db.String(64), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Define relationship with applications
    applications = db.relationship('Application', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_authenticated(self):
        return True


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    application_type = db.Column(db.String(50), nullable=False)  # Learning License, Driving License, Renewal, Change Details
    status = db.Column(db.String(20), default='Pending')  # Pending, Verified, Approved, Rejected, Issued
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    rejected_reason = db.Column(db.String(256), nullable=True)
    estimated_completion = db.Column(db.DateTime, nullable=True)
    
    # Define relationship with documents
    documents = db.relationship('Document', backref='application', lazy=True)
    # Define relationship with payments
    payments = db.relationship('Payment', backref='application', lazy=True)
    # Define relationship with driving license (for license applications)
    license = db.relationship('License', backref='application', uselist=False, lazy=True)


class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    document_type = db.Column(db.String(50), nullable=False)  # Aadhar, Passport, etc.
    document_data = db.Column(db.LargeBinary, nullable=False)
    filename = db.Column(db.String(100), nullable=False)
    mime_type = db.Column(db.String(50), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_id = db.Column(db.String(50), unique=True, nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Pending, Completed, Failed
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)


class License(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    license_number = db.Column(db.String(20), unique=True, nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)
    expiry_date = db.Column(db.DateTime, nullable=False)
    license_type = db.Column(db.String(50), nullable=False)  # Learning, Permanent
    vehicle_categories = db.Column(db.String(100), nullable=False)  # Two Wheeler, Four Wheeler, etc.


class TestSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    rto_name = db.Column(db.String(100), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    slot_time = db.Column(db.String(20), nullable=False)
    is_booked = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RTO(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(256), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    city = db.Column(db.String(64), nullable=False)
    state = db.Column(db.String(64), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

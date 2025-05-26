from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, TextAreaField, DateField, FileField, HiddenField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Optional
from datetime import date, datetime, timedelta
import re

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')


class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    first_name = StringField('First Name', validators=[DataRequired(), Length(max=64)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(max=64)])
    dob = DateField('Date of Birth', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')], validators=[DataRequired()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    # Using empty strings as default values for address fields
    address = HiddenField('Address', default='')
    pincode = HiddenField('PIN Code', default='')
    city = HiddenField('City', default='')
    state = HiddenField('State', default='')
    submit = SubmitField('Register')

    def validate_dob(self, dob):
        today = date.today()
        age = today.year - dob.data.year - ((today.month, today.day) < (dob.data.month, dob.data.day))
        if age < 18:
            raise ValidationError('You must be at least 18 years old to register.')
    
    def validate_mobile(self, mobile):
        if not re.match(r'^\d{10,15}$', mobile.data):
            raise ValidationError('Please enter a valid mobile number (10-15 digits).')


class LearningLicenseForm(FlaskForm):
    # Personal Information
    first_name = StringField('First Name', validators=[DataRequired(), Length(max=64)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(max=64)])
    father_name = StringField('Father\'s Name', validators=[DataRequired(), Length(max=64)])
    mother_name = StringField('Mother\'s Name', validators=[DataRequired(), Length(max=64)])
    dob = DateField('Date of Birth', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')], validators=[DataRequired()])
    place_of_birth = StringField('Place of Birth', validators=[DataRequired(), Length(max=64)])
    marital_status = SelectField('Marital Status', 
                               choices=[('single', 'Single'), 
                                       ('married', 'Married'), 
                                       ('divorced', 'Divorced'),
                                       ('widowed', 'Widowed')], 
                               validators=[DataRequired()])
    
    # Contact Information
    email = StringField('Email', validators=[DataRequired(), Email()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), Length(min=10, max=15)])
    emergency_contact = StringField('Emergency Contact', validators=[DataRequired(), Length(min=10, max=15)])
    emergency_contact_name = StringField('Emergency Contact Name', validators=[DataRequired(), Length(max=64)])
    
    # Address Information
    address = TextAreaField('Permanent Address', validators=[DataRequired(), Length(max=256)])
    pincode = StringField('PIN Code', validators=[DataRequired(), Length(min=6, max=10)])
    city = StringField('City', validators=[DataRequired(), Length(max=64)])
    state = StringField('State', validators=[DataRequired(), Length(max=64)])
    
    # License Type (pre-selected)
    license_type = HiddenField('License Type', default='Learning License')
    
    # Medical Information
    aadhar_number = StringField('Aadhar Number', validators=[DataRequired(), Length(min=12, max=12)])
    blood_group = SelectField('Blood Group', 
                             choices=[('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), 
                                      ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')], 
                             validators=[DataRequired()])
    identification_mark = StringField('Identification Mark', validators=[DataRequired()])
    medical_fitness = BooleanField('I declare that I do not suffer from any disease or disability likely to cause harm to the public or myself while driving', validators=[DataRequired()])
    any_disability = SelectField('Do you have any disability?', 
                                choices=[('no', 'No'), 
                                        ('yes', 'Yes')], 
                                default='no',
                                validators=[DataRequired()])
    disability_details = TextAreaField('If yes, provide details', validators=[])
    
    # Citizenship Information
    citizenship = SelectField('Citizenship', 
                           choices=[('indian', 'Indian'), 
                                   ('other', 'Other')], 
                           default='indian',
                           validators=[DataRequired()])
    
    # Previous License Information
    has_previous_license = SelectField('Have you ever held a driving license?', 
                                    choices=[('no', 'No'), 
                                            ('yes', 'Yes')], 
                                    default='no',
                                    validators=[DataRequired()])
    previous_license_number = StringField('Previous License Number (if applicable)')
    previous_license_authority = StringField('Previous Licensing Authority (if applicable)')
    
    # Document uploads
    photo_id = FileField('Photo ID Proof (Aadhar/Passport)', validators=[DataRequired()])
    address_proof = FileField('Address Proof', validators=[DataRequired()])
    passport_photo = FileField('Passport Size Photo', validators=[DataRequired()])
    
    # Vehicle categories
    vehicle_category = SelectField('Vehicle Category', 
                                 choices=[('two_wheeler', 'Two Wheeler'), 
                                         ('four_wheeler', 'Four Wheeler (Car)'), 
                                         ('commercial', 'Commercial Vehicle')], 
                                 validators=[DataRequired()])
    submit = SubmitField('Submit Application')
    
    def validate_dob(self, dob):
        today = date.today()
        age = today.year - dob.data.year - ((today.month, today.day) < (dob.data.month, dob.data.day))
        if age < 18:
            raise ValidationError('You must be at least 18 years old to apply for a license.')
    
    def validate_mobile(self, mobile):
        if not re.match(r'^\d{10,15}$', mobile.data):
            raise ValidationError('Please enter a valid mobile number (10-15 digits).')


class DrivingLicenseForm(FlaskForm):
    application_id = StringField('Learning License Application ID', validators=[DataRequired()])
    verify_application = SubmitField('Verify Application')
    
    # Vehicle category will be pre-filled from the learning license application
    vehicle_category = HiddenField('Vehicle Category')
    
    # Test slot booking
    rto_id = HiddenField('RTO ID')
    slot_date = DateField('Test Date', validators=[DataRequired()])
    slot_time = SelectField('Test Time', 
                           choices=[('09:00 AM', '09:00 AM'), 
                                   ('11:00 AM', '11:00 AM'), 
                                   ('02:00 PM', '02:00 PM'), 
                                   ('04:00 PM', '04:00 PM')], 
                           validators=[DataRequired()])
    
    # Declarations
    declaration = BooleanField('I declare that all the information provided is correct and I am eligible to apply for a Driving License', validators=[DataRequired()])
    
    submit = SubmitField('Book Slot')

    def validate_slot_date(self, slot_date):
        today = date.today()
        if slot_date.data < today:
            raise ValidationError('Test date cannot be in the past.')
        
        # Ensure slot booking is at least 3 days in advance
        min_date = today + timedelta(days=3)
        if slot_date.data < min_date:
            raise ValidationError(f'Test date must be at least 3 days from today ({min_date.strftime("%Y-%m-%d")}).')
        
        # Ensure slot booking is not more than 30 days in advance
        max_date = today + timedelta(days=30)
        if slot_date.data > max_date:
            raise ValidationError(f'Test date cannot be more than 30 days in advance ({max_date.strftime("%Y-%m-%d")}).')


class RenewLicenseForm(FlaskForm):
    license_number = StringField('Driving License Number', validators=[DataRequired()])
    reason = SelectField('Reason for Renewal', 
                       choices=[('expiry', 'License Expired/Expiring'), 
                               ('damaged', 'License Damaged'), 
                               ('lost', 'License Lost')], 
                       validators=[DataRequired()])
    submit = SubmitField('Proceed to Payment')


class FetchLicenseForm(FlaskForm):
    license_number = StringField('Driving License Number', validators=[DataRequired()])
    fetch = SubmitField('Fetch Details')

class ChangeDetailsForm(FlaskForm):
    license_number = HiddenField('Driving License Number', validators=[DataRequired()])
    
    # Field selection checkboxes
    update_address = BooleanField('Update Address Information')
    update_contact = BooleanField('Update Contact Information')
    
    # Address fields
    current_address = HiddenField('Current Address')
    current_pincode = HiddenField('Current PIN Code')
    current_city = HiddenField('Current City')
    current_state = HiddenField('Current State')
    
    address = TextAreaField('New Address', validators=[Optional(), Length(max=256)])
    pincode = StringField('New PIN Code', validators=[Optional(), Length(min=6, max=10)])
    city = StringField('New City', validators=[Optional(), Length(max=64)])
    state = StringField('New State', validators=[Optional(), Length(max=64)])
    address_proof = FileField('Address Proof Document (Utility Bill/Rental Agreement/etc.)', validators=[Optional()])
    
    # Contact fields
    current_mobile = HiddenField('Current Mobile Number')
    mobile = StringField('New Mobile Number', validators=[Optional(), Length(min=10, max=15)])
    identity_proof = FileField('Identity Proof Document (Aadhar/PAN/Passport)', validators=[Optional()])
    
    submit = SubmitField('Update Details')
    
    def validate_address_proof(self, address_proof):
        if self.update_address.data and not address_proof.data:
            raise ValidationError('Address proof is required when updating address information.')
            
    def validate_identity_proof(self, identity_proof):
        if self.update_contact.data and not identity_proof.data:
            raise ValidationError('Identity proof is required when updating contact information.')


class StatusCheckForm(FlaskForm):
    reference_number = StringField('Application ID / License Number', validators=[DataRequired()])
    submit = SubmitField('Check Status')


class AdminLoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class ApplicationFilterForm(FlaskForm):
    status = SelectField('Status', 
                       choices=[('all', 'All'), 
                               ('Pending', 'Pending'), 
                               ('Verified', 'Verified'), 
                               ('Approved', 'Approved'), 
                               ('Rejected', 'Rejected'), 
                               ('Issued', 'Issued')], 
                       default='all')
    application_type = SelectField('Application Type', 
                                 choices=[('all', 'All'), 
                                         ('Learning License', 'Learning License'), 
                                         ('Driving License', 'Driving License'), 
                                         ('Renewal', 'Renewal'), 
                                         ('Change Details', 'Change Details')], 
                                 default='all')
    date_from = DateField('From Date', validators=[], default=date.today() - timedelta(days=30))
    date_to = DateField('To Date', validators=[], default=date.today())
    submit = SubmitField('Filter')


class ApplicationActionForm(FlaskForm):
    application_id = HiddenField('Application ID', validators=[DataRequired()])
    action = SelectField('Action', choices=[('approve', 'Approve'), ('reject', 'Reject')], validators=[DataRequired()])
    reason = TextAreaField('Reason (Required for rejection)')
    submit = SubmitField('Submit')
    
    def validate_reason(self, reason):
        if self.action.data == 'reject' and not reason.data:
            raise ValidationError('Reason is required when rejecting an application.')


class PaymentForm(FlaskForm):
    application_id = HiddenField('Application ID', validators=[DataRequired()])
    amount = HiddenField('Amount', validators=[DataRequired()])
    application_type = HiddenField('Application Type', validators=[DataRequired()])
    card_number = StringField('Card Number', validators=[DataRequired(), Length(min=16, max=16)])
    expiry_date = StringField('Expiry Date (MM/YY)', validators=[DataRequired()])
    cvv = StringField('CVV', validators=[DataRequired(), Length(min=3, max=3)])
    name_on_card = StringField('Name on Card', validators=[DataRequired()])
    submit = SubmitField('Pay Now')
    
    def validate_expiry_date(self, expiry_date):
        if not re.match(r'^(0[1-9]|1[0-2])\/([0-9]{2})$', expiry_date.data):
            raise ValidationError('Please enter a valid expiry date in MM/YY format.')
        
        month, year = expiry_date.data.split('/')
        expiry = datetime(2000 + int(year), int(month), 1)
        
        if expiry < datetime.now():
            raise ValidationError('Your card has expired.')

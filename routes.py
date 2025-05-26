from flask import render_template, redirect, url_for, flash, request, session, jsonify, send_file
from app import app, db
from models import User, Application, Document, Payment, License, TestSlot, RTO
from forms import (LoginForm, RegistrationForm, LearningLicenseForm, DrivingLicenseForm,
                 RenewLicenseForm, ChangeDetailsForm, StatusCheckForm, AdminLoginForm,
                 ApplicationFilterForm, ApplicationActionForm, PaymentForm, FetchLicenseForm)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os
import re
import uuid
import random
import string
import logging
import requests
import json
from functools import wraps
from utils import generate_application_id, generate_license_number

# Setup sample RTOs for demonstration
def setup_rtos():
    if RTO.query.count() == 0:
        rtos = [
            RTO(name="RTO Central Delhi", address="Indraprastha, New Delhi", pincode="110002", city="New Delhi", state="Delhi", latitude=28.6315, longitude=77.2167),
            RTO(name="RTO South Delhi", address="Mehrauli, New Delhi", pincode="110030", city="New Delhi", state="Delhi", latitude=28.5244, longitude=77.1855),
            RTO(name="RTO North Delhi", address="Civil Lines, New Delhi", pincode="110054", city="New Delhi", state="Delhi", latitude=28.6785, longitude=77.2215),
            RTO(name="RTO East Delhi", address="Mayur Vihar, New Delhi", pincode="110091", city="New Delhi", state="Delhi", latitude=28.6092, longitude=77.3021),
            RTO(name="RTO West Delhi", address="Janakpuri, New Delhi", pincode="110058", city="New Delhi", state="Delhi", latitude=28.6303, longitude=77.0912),
        ]
        for rto in rtos:
            db.session.add(rto)
        db.session.commit()
        logging.info("Sample RTOs added to the database")

# Create admin user if not exists
def create_admin_user():
    admin = User.query.filter_by(username="admin").first()
    if not admin:
        admin = User(
            username="admin",
            email="admin@example.com",
            first_name="Admin",
            last_name="User",
            dob=datetime.strptime("1990-01-01", "%Y-%m-%d"),
            gender="male",
            mobile="1234567890",
            address="Admin Office",
            pincode="110001",
            city="New Delhi",
            state="Delhi",
            is_admin=True
        )
        admin.set_password("admin@123")
        db.session.add(admin)
        db.session.commit()
        logging.info("Admin user created")

# Execute setup functions when app starts
with app.app_context():
    setup_rtos()
    create_admin_user()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin', False):
            flash('You do not have permission to access this page', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Route for home page
@app.route('/')
def index():
    return render_template('index.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        if session.get('is_admin', False):
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('index'))
        
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and user.check_password(form.password.data):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            
            next_page = request.args.get('next')
            
            # Handle admin user - redirect to admin dashboard
            if user.is_admin:
                flash('Admin login successful!', 'success')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('admin_dashboard'))
            
            # Regular user
            flash('Login successful!', 'success')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html', form=form)

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if username or email already exists
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already taken', 'danger')
            return render_template('register.html', form=form)
            
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered', 'danger')
            return render_template('register.html', form=form)
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            dob=form.dob.data,
            gender=form.gender.data,
            mobile=form.mobile.data,
            address=form.address.data,
            pincode=form.pincode.data,
            city=form.city.data,
            state=form.state.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

# Logout route
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('is_admin', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

# Learning License Application route
@app.route('/learning-license', methods=['GET', 'POST'])
@login_required
def learning_license():
    form = LearningLicenseForm()
    if form.validate_on_submit():
        # Generate application ID
        application_id = generate_application_id('LL')
        
        # Create application
        application = Application(
            application_id=application_id,
            user_id=session['user_id'],
            application_type='Learning License',
            status='Pending',
            estimated_completion=datetime.utcnow() + timedelta(days=7)
        )
        db.session.add(application)
        db.session.commit()
        
        # Handle document uploads (could be improved with proper file storage)
        # This is simplified for demo purposes
        if form.photo_id.data:
            photo_id_doc = Document(
                application_id=application.id,
                document_type='Photo ID',
                document_data=b'', # Placeholder for actual file data
                filename=secure_filename(form.photo_id.data.filename),
                mime_type=form.photo_id.data.content_type
            )
            db.session.add(photo_id_doc)
            
        if form.address_proof.data:
            address_proof_doc = Document(
                application_id=application.id,
                document_type='Address Proof',
                document_data=b'', # Placeholder for actual file data
                filename=secure_filename(form.address_proof.data.filename),
                mime_type=form.address_proof.data.content_type
            )
            db.session.add(address_proof_doc)
            
        if form.passport_photo.data:
            passport_photo_doc = Document(
                application_id=application.id,
                document_type='Passport Photo',
                document_data=b'', # Placeholder for actual file data
                filename=secure_filename(form.passport_photo.data.filename),
                mime_type=form.passport_photo.data.content_type
            )
            db.session.add(passport_photo_doc)
            
        db.session.commit()
        
        # Store form data in session for payment step
        session['application_data'] = {
            'application_id': application.id,
            'application_type': 'Learning License',
            'amount': 250.00
        }
        
        flash('Application submitted successfully! Proceed to payment.', 'success')
        return redirect(url_for('payment'))
    
    return render_template('learning_license.html', form=form)

# Driving License Application route
@app.route('/driving-license', methods=['GET', 'POST'])
@login_required
def driving_license():
    form = DrivingLicenseForm()
    user_id = session['user_id']
    
    # Get RTOs for map display
    rtos = RTO.query.all()
    application_verified = False
    application = None
    application_details = None
    
    # Check if the form was submitted for application ID verification
    if request.method == 'POST' and 'verify_application' in request.form:
        # Verify the application ID
        application_id = form.application_id.data
        application = Application.query.filter_by(
            application_id=application_id,
            application_type='Learning License',
            user_id=user_id
        ).first()
        
        if not application:
            flash('Invalid learning license application ID or the application does not belong to you', 'danger')
        elif application.status != 'Verified' and application.status != 'Approved':
            flash('Your learning license application has not been verified or approved yet', 'danger')
        else:
            # Get application details from form submission data
            application_details = User.query.get(user_id)
            
            # Create a temporary attribute for vehicle category from the learning license application
            # Try to find the vehicle category in the learning license form data
            learning_license_application = application
            
            # Create a class to hold application details with vehicle_category
            class ApplicationDetails:
                pass
            
            app_details = ApplicationDetails()
            app_details.__dict__.update(application_details.__dict__)
            
            # Set default vehicle category
            app_details.vehicle_category = 'two_wheeler'
            
            # Update application_details to our new object with vehicle_category
            application_details = app_details
            application_verified = True
            
            # Set the vehicle category field in the form
            form.vehicle_category.data = application_details.vehicle_category
            
            flash('Application verified! Please select a test slot and proceed', 'success')
    
    # Check if the form was submitted for test slot booking
    elif form.validate_on_submit() and 'application_id' in request.form and form.declaration.data:
        verified_application_id = form.application_id.data
        application = Application.query.filter_by(
            application_id=verified_application_id,
            application_type='Learning License',
            user_id=user_id
        ).first()
        
        if not application:
            flash('Invalid application ID', 'danger')
            return redirect(url_for('driving_license'))
        
        # Check if the RTO ID is selected
        if not form.rto_id.data:
            flash('Please select an RTO from the map', 'danger')
            # Re-verify the application to maintain the form state
            application_details = User.query.get(user_id)
            # Create a temporary attribute for vehicle category
            class ApplicationDetails:
                pass
            app_details = ApplicationDetails()
            app_details.__dict__.update(application_details.__dict__)
            app_details.vehicle_category = 'two_wheeler'
            application_details = app_details
            application_verified = True
            form.vehicle_category.data = application_details.vehicle_category
            return render_template('driving_license.html', form=form, rtos=rtos, 
                                  application_verified=True, 
                                  application=application, 
                                  application_details=application_details)
        
        # Generate application ID for driving license
        dl_application_id = generate_application_id('DL')
        
        # Create application
        dl_application = Application(
            application_id=dl_application_id,
            user_id=user_id,
            application_type='Driving License',
            status='Pending',
            estimated_completion=datetime.utcnow() + timedelta(days=15)
        )
        db.session.add(dl_application)
        db.session.commit()
        
        # Create test slot
        rto = RTO.query.get(form.rto_id.data)
        if not rto:
            flash('Selected RTO is invalid', 'danger')
            return redirect(url_for('driving_license'))
        
        test_slot = TestSlot(
            application_id=dl_application.id,
            rto_name=rto.name,
            slot_date=form.slot_date.data,
            slot_time=form.slot_time.data,
            is_booked=True
        )
        db.session.add(test_slot)
        db.session.commit()
        
        # Store form data in session for payment step
        session['application_data'] = {
            'application_id': dl_application.id,
            'application_type': 'Driving License',
            'amount': 500.00
        }
        
        flash('Slot booked successfully! Proceed to payment.', 'success')
        return redirect(url_for('payment'))
    
    return render_template('driving_license.html', form=form, rtos=rtos, 
                          application_verified=application_verified, 
                          application=application, 
                          application_details=application_details)

# License Renewal route
@app.route('/renew-license', methods=['GET', 'POST'])
@login_required
def renew_license():
    form = RenewLicenseForm()
    
    if form.validate_on_submit():
        # Validate if license number exists and belongs to the user
        license_obj = License.query.filter_by(license_number=form.license_number.data).first()
        if not license_obj or license_obj.application.user_id != session['user_id']:
            flash('Invalid license number', 'danger')
            return render_template('renew_license.html', form=form)
        
        # Generate application ID
        application_id = generate_application_id('RN')
        
        # Create application
        application = Application(
            application_id=application_id,
            user_id=session['user_id'],
            application_type='Renewal',
            status='Pending',
            estimated_completion=datetime.utcnow() + timedelta(days=10)
        )
        db.session.add(application)
        db.session.commit()
        
        # Store form data in session for payment step
        session['application_data'] = {
            'application_id': application.id,
            'application_type': 'Renewal',
            'amount': 300.00
        }
        
        flash('Renewal application submitted successfully! Proceed to payment.', 'success')
        return redirect(url_for('payment'))
    
    return render_template('renew_license.html', form=form)

# Change Details route
@app.route('/change-details', methods=['GET', 'POST'])
@login_required
def change_details():
    fetch_form = FetchLicenseForm()
    change_form = ChangeDetailsForm()
    user_details = None
    license_data = None
    
    # Step 1: Fetch license data
    if fetch_form.validate_on_submit() and fetch_form.fetch.data:
        license_number = fetch_form.license_number.data
        license_obj = License.query.filter_by(license_number=license_number).first()
        
        if not license_obj or license_obj.application.user_id != session['user_id']:
            flash('Invalid license number or license does not belong to you', 'danger')
            return render_template('change_details.html', fetch_form=fetch_form, show_step=1)
        
        # Get user details
        user = User.query.get(session['user_id'])
        if not user:
            flash('User details not found', 'danger')
            return render_template('change_details.html', fetch_form=fetch_form, show_step=1)
        
        # Store license data
        session['change_details_license'] = license_number
        
        # Populate change form with current values
        change_form.license_number.data = license_number
        change_form.current_address.data = user.address
        change_form.current_pincode.data = user.pincode
        change_form.current_city.data = user.city
        change_form.current_state.data = user.state
        change_form.current_mobile.data = user.mobile
        
        # Get license details
        license_data = {
            'number': license_obj.license_number,
            'type': license_obj.license_type,
            'issue_date': license_obj.issue_date.strftime('%d-%m-%Y'),
            'expiry_date': license_obj.expiry_date.strftime('%d-%m-%Y')
        }
        
        user_details = {
            'name': f"{user.first_name} {user.last_name}",
            'address': user.address,
            'pincode': user.pincode,
            'city': user.city,
            'state': user.state,
            'mobile': user.mobile
        }
        
        # Proceed to step 2
        return render_template('change_details.html', 
                             fetch_form=fetch_form, 
                             change_form=change_form, 
                             user_details=user_details,
                             license_data=license_data,
                             show_step=2)
    
    # Step 2: Process changes to selected fields
    elif change_form.validate_on_submit() and change_form.submit.data:
        license_number = change_form.license_number.data
        
        # Verify the license exists and belongs to the user
        license_obj = License.query.filter_by(license_number=license_number).first()
        if not license_obj or license_obj.application.user_id != session['user_id']:
            flash('Invalid license number', 'danger')
            return redirect(url_for('change_details'))
        
        # Check if any field is selected for update
        if not change_form.update_address.data and not change_form.update_contact.data:
            flash('Please select at least one field to update', 'warning')
            
            # Re-populate the form with user details
            user = User.query.get(session['user_id'])
            user_details = {
                'name': f"{user.first_name} {user.last_name}",
                'address': user.address,
                'pincode': user.pincode,
                'city': user.city,
                'state': user.state,
                'mobile': user.mobile
            }
            
            license_data = {
                'number': license_obj.license_number,
                'type': license_obj.license_type,
                'issue_date': license_obj.issue_date.strftime('%d-%m-%Y'),
                'expiry_date': license_obj.expiry_date.strftime('%d-%m-%Y')
            }
            
            return render_template('change_details.html', 
                                 fetch_form=fetch_form, 
                                 change_form=change_form, 
                                 user_details=user_details,
                                 license_data=license_data,
                                 show_step=2)
        
        # Generate application ID
        application_id = generate_application_id('CD')
        
        # Create application
        application = Application(
            application_id=application_id,
            user_id=session['user_id'],
            application_type='Change Details',
            status='Pending',
            estimated_completion=datetime.utcnow() + timedelta(days=5)
        )
        db.session.add(application)
        db.session.commit()
        
        # Update user details based on selected fields
        user = User.query.get(session['user_id'])
        
        if user:
            changes_made = []
            
            # Handle document uploads
            if change_form.update_address.data and change_form.address_proof.data:
                address_proof_file = change_form.address_proof.data
                # Save the address proof document
                address_proof_doc = Document(
                    application_id=application.id,
                    document_type='Address Proof',
                    document_data=address_proof_file.read(),
                    filename=secure_filename(address_proof_file.filename),
                    mime_type=address_proof_file.content_type
                )
                db.session.add(address_proof_doc)
            
            if change_form.update_contact.data and change_form.identity_proof.data:
                identity_proof_file = change_form.identity_proof.data
                # Save the identity proof document
                identity_proof_doc = Document(
                    application_id=application.id,
                    document_type='Identity Proof',
                    document_data=identity_proof_file.read(),
                    filename=secure_filename(identity_proof_file.filename),
                    mime_type=identity_proof_file.content_type
                )
                db.session.add(identity_proof_doc)
            
            # Update address fields if selected
            if change_form.update_address.data:
                if change_form.address.data:
                    user.address = change_form.address.data
                    changes_made.append("Address")
                if change_form.pincode.data:
                    user.pincode = change_form.pincode.data
                    changes_made.append("PIN Code")
                if change_form.city.data:
                    user.city = change_form.city.data
                    changes_made.append("City")
                if change_form.state.data:
                    user.state = change_form.state.data
                    changes_made.append("State")
            
            # Update contact information if selected
            if change_form.update_contact.data and change_form.mobile.data:
                user.mobile = change_form.mobile.data
                changes_made.append("Mobile Number")
            
            db.session.commit()
            
            if changes_made:
                flash(f'Successfully updated: {", ".join(changes_made)}', 'success')
                # Store application ID in session for status display
                session['last_application_id'] = application_id
                return redirect(url_for('application_status'))
            else:
                flash('No fields were updated. Please enter values for the fields you want to change.', 'warning')
                db.session.delete(application)
                db.session.commit()
                return redirect(url_for('change_details'))
    
    # Clean up session if we're starting fresh
    if request.method == 'GET':
        if 'change_details_license' in session:
            session.pop('change_details_license', None)
    
    # Default to step 1
    return render_template('change_details.html', fetch_form=fetch_form, show_step=1)

# Application Status Check route
@app.route('/application-status', methods=['GET', 'POST'])
def application_status():
    form = StatusCheckForm()
    application = None
    
    # Check for stored application ID in session
    last_app_id = session.get('last_application_id')
    
    if form.validate_on_submit():
        reference = form.reference_number.data
        
        # Check if it's an application ID
        application = Application.query.filter_by(application_id=reference).first()
        
        # If not an application ID, check if it's a license number
        if not application:
            license_obj = License.query.filter_by(license_number=reference).first()
            if license_obj:
                application = license_obj.application
        
        if not application:
            flash('No application found with the given reference number', 'danger')
    # If we have a last application ID in session and no form submission, use it to populate the status
    elif request.method == 'GET' and last_app_id:
        application = Application.query.filter_by(application_id=last_app_id).first()
    
    return render_template('application_status.html', form=form, application=application)

# RC Details route
@app.route('/rc-details', methods=['GET'])
def rc_details():
    try:
        return render_template('rc_details.html')
    except Exception as e:
        app.logger.error(f"Error in rc_details route: {str(e)}")
        return "An error occurred", 500

# Payment route
@app.route('/payment', methods=['GET', 'POST'])
@login_required
def payment():
    # Check if application data is in session
    if 'application_data' not in session:
        flash('No payment information found', 'danger')
        return redirect(url_for('index'))
    
    application_data = session['application_data']
    application = Application.query.get(application_data['application_id'])
    
    if not application:
        flash('Application not found', 'danger')
        session.pop('application_data', None)
        return redirect(url_for('index'))
    
    form = PaymentForm(
        application_id=application.id,
        amount=application_data['amount'],
        application_type=application_data['application_type']
    )
    
    if form.validate_on_submit():
        # Generate a fake payment ID
        payment_id = 'PAY-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        
        # Create payment record
        payment = Payment(
            application_id=application.id,
            amount=float(form.amount.data) if form.amount.data else 0.0,
            payment_id=payment_id,
            status='Completed'
        )
        db.session.add(payment)
        
        # Update application status
        application.status = 'Verified'
        
        # Store application_id for confirmation
        confirmed_application_id = application.application_id
        license_number = None
        
        # For learning license and driving license applications, create a license entry
        if application.application_type in ['Learning License', 'Driving License']:
            license_type = 'Learning' if application.application_type == 'Learning License' else 'Permanent'
            
            # Generate license number
            license_number = generate_license_number(license_type)
            
            # Calculate expiry date (1 year for learning, 20 years for permanent)
            if license_type == 'Learning':
                expiry_date = datetime.utcnow() + timedelta(days=365)
            else:
                expiry_date = datetime.utcnow() + timedelta(days=365 * 20)
            
            # Create license
            license_obj = License(
                license_number=license_number,
                application_id=application.id,
                issue_date=datetime.utcnow(),
                expiry_date=expiry_date,
                license_type=license_type,
                vehicle_categories=application.application_type
            )
            db.session.add(license_obj)
        
        db.session.commit()
        
        # Clear application data from session
        session.pop('application_data', None)
        
        if application.application_type == 'Learning License':
            flash(f'Payment successful! Your Learning License Application ID is {confirmed_application_id}. Please keep this ID for applying for a Driving License later.', 'success')
        elif application.application_type == 'Driving License' and license_number:
            flash(f'Payment successful! Your Driving License Number is {license_number}. This is linked to your application ID {confirmed_application_id}.', 'success')
        else:
            flash('Payment successful! Your application has been processed.', 'success')
            
        # Store the application ID in a session variable so it can be displayed on the status page
        session['last_application_id'] = confirmed_application_id
        
        return redirect(url_for('application_status'))
    
    return render_template('payment.html', form=form, application=application)

# Admin Login redirect to regular login
@app.route('/admin/login', methods=['GET'])
def admin_login():
    if 'user_id' in session and session.get('is_admin', False):
        return redirect(url_for('admin_dashboard'))
    
    # Redirect to regular login page
    return redirect(url_for('login', next=url_for('admin_dashboard')))

# Admin Dashboard route
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    # Count applications by status
    status_counts = {
        'Pending': Application.query.filter_by(status='Pending').count(),
        'Verified': Application.query.filter_by(status='Verified').count(),
        'Approved': Application.query.filter_by(status='Approved').count(),
        'Rejected': Application.query.filter_by(status='Rejected').count(),
        'Issued': Application.query.filter_by(status='Issued').count()
    }
    
    # Application type counts
    learning_license_count = Application.query.filter_by(application_type='Learning License').count()
    driving_license_count = Application.query.filter_by(application_type='Driving License').count()
    renewal_count = Application.query.filter_by(application_type='Renewal').count()
    change_details_count = Application.query.filter_by(application_type='Change Details').count()
    
    # Pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    # Get recent applications
    recent_applications = Application.query.order_by(Application.created_at.desc()).limit(10).all()
    
    # Action form for application actions
    action_form = ApplicationActionForm()
    
    return render_template('admin/dashboard.html', 
                          status_counts=status_counts,
                          learning_license_count=learning_license_count,
                          driving_license_count=driving_license_count,
                          renewal_count=renewal_count,
                          change_details_count=change_details_count,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending,
                          recent_applications=recent_applications,
                          action_form=action_form)

# Admin Learning License route
@app.route('/admin/learning-license')
@admin_required
def admin_learning_license():
    # Get the filter form
    filter_form = ApplicationFilterForm()
    
    # Parse filter parameters
    status = request.args.get('status', 'all')
    date_from_str = request.args.get('date_from', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to_str = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    
    try:
        date_from = datetime.strptime(date_from_str, '%Y-%m-%d')
        date_to = datetime.strptime(date_to_str, '%Y-%m-%d')
        date_to = date_to.replace(hour=23, minute=59, second=59)  # End of the day
    except ValueError:
        date_from = datetime.now() - timedelta(days=30)
        date_to = datetime.now()
    
    # Set form values from request arguments
    filter_form.status.data = status
    filter_form.date_from.data = date_from
    filter_form.date_to.data = date_to
    
    # Build the query for learning license applications
    query = Application.query.filter_by(application_type='Learning License')
    
    # Apply date filter
    query = query.filter(Application.created_at.between(date_from, date_to))
    
    # Apply status filter if not "all"
    if status != 'all':
        query = query.filter(Application.status == status)
    
    # Get paginated results
    page = request.args.get('page', 1, type=int)
    applications = query.order_by(Application.created_at.desc()).paginate(page=page, per_page=10)
    
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    # Action form for application actions
    action_form = ApplicationActionForm()
    
    return render_template('admin/learning_license.html',
                          applications=applications,
                          filter_form=filter_form,
                          action_form=action_form,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending)

# Admin Driving License route
@app.route('/admin/driving-license')
@admin_required
def admin_driving_license():
    # Get the filter form
    filter_form = ApplicationFilterForm()
    
    # Parse filter parameters
    status = request.args.get('status', 'all')
    date_from_str = request.args.get('date_from', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to_str = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    
    try:
        date_from = datetime.strptime(date_from_str, '%Y-%m-%d')
        date_to = datetime.strptime(date_to_str, '%Y-%m-%d')
        date_to = date_to.replace(hour=23, minute=59, second=59)  # End of the day
    except ValueError:
        date_from = datetime.now() - timedelta(days=30)
        date_to = datetime.now()
    
    # Set form values from request arguments
    filter_form.status.data = status
    filter_form.date_from.data = date_from
    filter_form.date_to.data = date_to
    
    # Build the query for driving license applications
    query = Application.query.filter_by(application_type='Driving License')
    
    # Apply date filter
    query = query.filter(Application.created_at.between(date_from, date_to))
    
    # Apply status filter if not "all"
    if status != 'all':
        query = query.filter(Application.status == status)
    
    # Get paginated results
    page = request.args.get('page', 1, type=int)
    applications = query.order_by(Application.created_at.desc()).paginate(page=page, per_page=10)
    
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    # Action form for application actions
    action_form = ApplicationActionForm()
    
    return render_template('admin/driving_license.html',
                          applications=applications,
                          filter_form=filter_form,
                          action_form=action_form,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending)

# Admin Renewal route
@app.route('/admin/renewal')
@admin_required
def admin_renewal():
    # Get the filter form
    filter_form = ApplicationFilterForm()
    
    # Parse filter parameters
    status = request.args.get('status', 'all')
    date_from_str = request.args.get('date_from', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to_str = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    
    try:
        date_from = datetime.strptime(date_from_str, '%Y-%m-%d')
        date_to = datetime.strptime(date_to_str, '%Y-%m-%d')
        date_to = date_to.replace(hour=23, minute=59, second=59)  # End of the day
    except ValueError:
        date_from = datetime.now() - timedelta(days=30)
        date_to = datetime.now()
    
    # Set form values from request arguments
    filter_form.status.data = status
    filter_form.date_from.data = date_from
    filter_form.date_to.data = date_to
    
    # Build the query for renewal applications
    query = Application.query.filter_by(application_type='Renewal')
    
    # Apply date filter
    query = query.filter(Application.created_at.between(date_from, date_to))
    
    # Apply status filter if not "all"
    if status != 'all':
        query = query.filter(Application.status == status)
    
    # Get paginated results
    page = request.args.get('page', 1, type=int)
    applications = query.order_by(Application.created_at.desc()).paginate(page=page, per_page=10)
    
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    # Action form for application actions
    action_form = ApplicationActionForm()
    
    return render_template('admin/renewal.html',
                          applications=applications,
                          filter_form=filter_form,
                          action_form=action_form,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending)

# Admin Change Details route
@app.route('/admin/change-details')
@admin_required
def admin_change_details():
    # Get the filter form
    filter_form = ApplicationFilterForm()
    
    # Parse filter parameters
    status = request.args.get('status', 'all')
    date_from_str = request.args.get('date_from', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to_str = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    
    try:
        date_from = datetime.strptime(date_from_str, '%Y-%m-%d')
        date_to = datetime.strptime(date_to_str, '%Y-%m-%d')
        date_to = date_to.replace(hour=23, minute=59, second=59)  # End of the day
    except ValueError:
        date_from = datetime.now() - timedelta(days=30)
        date_to = datetime.now()
    
    # Set form values from request arguments
    filter_form.status.data = status
    filter_form.date_from.data = date_from
    filter_form.date_to.data = date_to
    
    # Build the query for change details applications
    query = Application.query.filter_by(application_type='Change Details')
    
    # Apply date filter
    query = query.filter(Application.created_at.between(date_from, date_to))
    
    # Apply status filter if not "all"
    if status != 'all':
        query = query.filter(Application.status == status)
    
    # Get paginated results
    page = request.args.get('page', 1, type=int)
    applications = query.order_by(Application.created_at.desc()).paginate(page=page, per_page=10)
    
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    # Action form for application actions
    action_form = ApplicationActionForm()
    
    return render_template('admin/change_details.html',
                          applications=applications,
                          filter_form=filter_form,
                          action_form=action_form,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending)

# Admin application action route
@app.route('/admin/application/<int:id>/action', methods=['POST'])
@admin_required
def application_action(id):
    application = Application.query.get_or_404(id)
    form = ApplicationActionForm()
    
    if form.validate_on_submit():
        action = form.action.data
        
        if action == 'approve':
            # If it's a driving license and was verified, upgrade to approved and generate license
            if application.application_type == 'Driving License' and application.status == 'Verified':
                application.status = 'Approved'
                
                # Generate license number
                license_number = generate_license_number('D')
                
                # Create license record (valid for 20 years)
                license_obj = License(
                    license_number=license_number,
                    application_id=application.id,
                    issue_date=datetime.utcnow(),
                    expiry_date=datetime.utcnow() + timedelta(days=365 * 20),
                    license_type='Permanent',
                    vehicle_categories=application.vehicle_category if hasattr(application, 'vehicle_category') else 'Two Wheeler'
                )
                db.session.add(license_obj)
                
                flash(f'Driving License application {application.application_id} has been approved. License Number: {license_number}', 'success')
            
            # If it's a learning license, just update status
            elif application.application_type == 'Learning License':
                application.status = 'Approved'
                flash(f'Learning License application {application.application_id} has been approved', 'success')
            
            # If it's a renewal, update the license expiry date
            elif application.application_type == 'Renewal':
                application.status = 'Approved'
                
                # Update the license expiry date (extend by 20 years from current date)
                if hasattr(application, 'license_number'):
                    license_obj = License.query.filter_by(license_number=application.license_number).first()
                    if license_obj:
                        license_obj.expiry_date = datetime.utcnow() + timedelta(days=365 * 20)
                
                flash(f'License renewal application {application.application_id} has been approved', 'success')
            
            # If it's a change details application, update user details
            elif application.application_type == 'Change Details':
                application.status = 'Approved'
                
                # Check if there are address changes to apply
                if hasattr(application, 'update_address') and application.update_address:
                    user = User.query.get(application.user_id)
                    if hasattr(application, 'new_address') and application.new_address:
                        user.address = application.new_address
                    if hasattr(application, 'new_city') and application.new_city:
                        user.city = application.new_city
                    if hasattr(application, 'new_state') and application.new_state:
                        user.state = application.new_state
                    if hasattr(application, 'new_pincode') and application.new_pincode:
                        user.pincode = application.new_pincode
                
                # Check if there are contact changes to apply
                if hasattr(application, 'update_contact') and application.update_contact:
                    user = User.query.get(application.user_id)
                    if hasattr(application, 'new_mobile') and application.new_mobile:
                        user.mobile = application.new_mobile
                
                flash(f'Change details application {application.application_id} has been approved', 'success')
            
            else:
                application.status = 'Approved'
                flash(f'Application {application.application_id} has been approved', 'success')
        
        elif action == 'reject':
            application.status = 'Rejected'
            application.rejected_reason = form.reason.data
            flash(f'Application {application.application_id} has been rejected', 'warning')
        
        db.session.commit()
    
    # Redirect based on application type
    if application.application_type == 'Learning License':
        return redirect(url_for('admin_learning_license'))
    elif application.application_type == 'Driving License':
        return redirect(url_for('admin_driving_license'))
    elif application.application_type == 'Renewal':
        return redirect(url_for('admin_renewal'))
    elif application.application_type == 'Change Details':
        return redirect(url_for('admin_change_details'))
    else:
        return redirect(url_for('admin_dashboard'))

# Geocode API route (using Nominatim)
@app.route('/api/geocode', methods=['GET'])
def geocode():
    pincode = request.args.get('pincode', '')
    
    if not pincode:
        return jsonify({'error': 'Pincode is required'}), 400
    
    # Use Nominatim to geocode the pincode
    try:
        response = requests.get(
            'https://nominatim.openstreetmap.org/search',
            params={
                'postalcode': pincode,
                'country': 'India',
                'format': 'json'
            },
            headers={'User-Agent': 'Smart Driving License Service'}
        )
        
        data = response.json()
        
        if not data:
            return jsonify({'error': 'No location found for this pincode'}), 404
        
        # Get the first result
        location = data[0]
        
        return jsonify({
            'lat': float(location['lat']),
            'lon': float(location['lon']),
            'display_name': location['display_name']
        })
    
    except Exception as e:
        logging.error(f"Geocoding error: {str(e)}")
        return jsonify({'error': 'Failed to geocode pincode'}), 500

# Get RTOs API route
@app.route('/api/rtos', methods=['GET'])
def get_rtos():
    rtos = RTO.query.all()
    
    rto_list = [{
        'id': rto.id,
        'name': rto.name,
        'lat': rto.latitude,
        'lon': rto.longitude,
        'address': rto.address,
        'city': rto.city,
        'state': rto.state
    } for rto in rtos]
    
    return jsonify(rto_list)

# Admin Manage Users route
@app.route('/admin/manage-users')
@admin_required
def admin_manage_users():
    # Get all users
    users = User.query.order_by(User.created_at.desc()).all()
    
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    return render_template('admin/manage_users.html',
                          users=users,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending)

# Admin Manage RTOs route
@app.route('/admin/manage-rtos')
@admin_required
def admin_manage_rtos():
    # Get all RTOs
    rtos = RTO.query.all()
    
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    return render_template('admin/manage_rtos.html',
                          rtos=rtos,
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending)

# Admin Add RTO route
@app.route('/admin/add-rto', methods=['POST'])
@admin_required
def admin_add_rto():
    # Get form data
    code = request.form.get('code')
    name = request.form.get('name')
    address = request.form.get('address')
    pincode = request.form.get('pincode')
    city = request.form.get('city')
    state = request.form.get('state')
    latitude = request.form.get('latitude')
    longitude = request.form.get('longitude')
    
    # Validate required fields
    if not all([code, name, address, pincode, city, state, latitude, longitude]):
        flash('All fields are required', 'danger')
        return redirect(url_for('admin_manage_rtos'))
    
    # Create new RTO
    try:
        new_rto = RTO(
            name=name,
            address=address,
            pincode=pincode,
            city=city,
            state=state,
            latitude=float(latitude),
            longitude=float(longitude)
        )
        db.session.add(new_rto)
        db.session.commit()
        flash(f'RTO "{name}" added successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding RTO: {str(e)}', 'danger')
    
    return redirect(url_for('admin_manage_rtos'))

# Admin Settings route
@app.route('/admin/settings')
@admin_required
def admin_settings():
    # Get pending counts for sidebar
    learning_license_pending = Application.query.filter_by(application_type='Learning License', status='Pending').count()
    driving_license_pending = Application.query.filter_by(application_type='Driving License', status='Verified').count()
    renewal_pending = Application.query.filter_by(application_type='Renewal', status='Pending').count()
    change_details_pending = Application.query.filter_by(application_type='Change Details', status='Pending').count()
    
    # Get application type counts for system information
    learning_license_count = Application.query.filter_by(application_type='Learning License').count()
    driving_license_count = Application.query.filter_by(application_type='Driving License').count()
    renewal_count = Application.query.filter_by(application_type='Renewal').count()
    change_details_count = Application.query.filter_by(application_type='Change Details').count()
    
    return render_template('admin/settings.html',
                          learning_license_pending=learning_license_pending,
                          driving_license_pending=driving_license_pending,
                          renewal_pending=renewal_pending,
                          change_details_pending=change_details_pending,
                          learning_license_count=learning_license_count,
                          driving_license_count=driving_license_count,
                          renewal_count=renewal_count,
                          change_details_count=change_details_count)

# Chatbot API route
@app.route('/api/chatbot', methods=['POST'])
def chatbot():
    data = request.get_json()
    message = data.get('message', '').lower()
    
    # Simple rule-based responses
    responses = {
        'learning license': 'To apply for a learning license, please click on "Apply for Learning License" on the homepage.',
        'driving license': 'To apply for a driving license, you must have a valid learning license first.',
        'renewal': 'You can renew your license by clicking on "Renew Driving License" on the homepage.',
        'change address': 'You can change your address by clicking on "Change Details" on the homepage.',
        'fees': 'The fees are: Learning License - ₹250, Driving License - ₹500, Renewal - ₹300.',
        'documents': 'You need to upload ID proof, address proof, and a passport size photo.',
        'status': 'You can check your application status by clicking on "DL Application Status" on the homepage.'
    }
    
    # Find the best matching key
    best_match = None
    best_score = 0
    
    for key in responses:
        if key in message:
            score = len(key)
            if score > best_score:
                best_score = score
                best_match = key
    
    if best_match:
        return jsonify({'response': responses[best_match]})
    else:
        return jsonify({'response': 'I\'m a simple chatbot. Ask me about learning license, driving license, renewal, fees, documents, or application status.'})

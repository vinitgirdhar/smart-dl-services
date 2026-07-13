# Smart Driving License Service

A comprehensive Government-to-Citizen (G2C) web portal built with Python Flask that simplifies all RTO (Regional Transport Office) tasks, including Learning License applications, Driving License applications, renewals, address changes, and admin approval workflows.

## Features

### Citizen Features
- **User Registration & Login** – Secure registration with password hashing and session management
- **Apply for Learning License** – Multi-step application form with document upload, payment simulation, and application ID generation
- **Apply for Driving License** – Slot booking with interactive map showing nearby RTOs (powered by Leaflet.js and Nominatim geocoding)
- **Renew Driving License** – Renew an existing license with simulated payment
- **Change Details** – Update address and contact information linked to a license
- **Application Status Check** – Track application status using an Application ID or License Number
- **Check RC Details** – Basic placeholder for vehicle registration certificate details
- **Chatbot Assistant** – Rule-based FAQ chatbot for common queries

### Admin Features
- **Admin Dashboard** – Statistics on Pending, Verified, Approved, Rejected, and Issued applications
- **Manage Applications** – Filter, search, approve, and reject applications (Learning License, Driving License, Renewal, Change Details)
- **Manage Users** – View all registered citizens
- **Manage RTOs** – Add and manage Regional Transport Office locations
- **System Settings** – View system information and application counts

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, Flask 3.1 |
| Database | SQLite (default) / PostgreSQL (via env var) |
| ORM | SQLAlchemy 2.0, Flask-SQLAlchemy |
| Frontend | HTML5, Bootstrap 5.3, Font Awesome 6 |
| Templating | Jinja2 |
| Maps | Leaflet.js + Nominatim API |
| Forms | Flask-WTF, WTForms |
| Auth | Werkzeug password hashing, Flask sessions |
| HTTP | Requests |
| Server | Gunicorn |

## Project Structure

```
smart-dl-services/
├── app.py               # Flask app factory, SQLAlchemy setup
├── main.py              # Entry point for running the server
├── models.py            # SQLAlchemy database models
├── routes.py            # All Flask route handlers and API endpoints
├── forms.py             # WTForms form definitions and validators
├── utils.py             # Helper functions (ID/license number generation)
├── pyproject.toml       # Project dependencies
├── scripts/
│   └── add_rtos.py      # Script to seed RTOs into the database
├── static/
│   ├── css/style.css    # Custom styles
│   └── js/
│       ├── app.js       # General app JavaScript
│       ├── chatbot.js   # Chatbot widget logic
│       └── map.js       # Leaflet.js map integration
└── templates/
    ├── layout.html              # Base template with nav, footer, chatbot
    ├── index.html               # Homepage
    ├── login.html               # Login page
    ├── register.html            # Registration page
    ├── learning_license.html    # Learning license application form
    ├── driving_license.html     # Driving license slot booking
    ├── renew_license.html       # License renewal form
    ├── change_details.html      # Change address/contact form
    ├── application_status.html  # Application status tracker
    ├── payment.html             # Payment simulation
    ├── rc_details.html          # RC details placeholder
    └── admin/
        ├── layout.html          # Admin base template
        ├── dashboard.html       # Admin dashboard
        ├── learning_license.html
        ├── driving_license.html
        ├── renewal.html
        ├── change_details.html
        ├── manage_users.html
        ├── manage_rtos.html
        └── settings.html
```

## Database Models

| Model | Description |
|---|---|
| `User` | Registered citizens with personal details |
| `Application` | All types of license applications |
| `Document` | Uploaded documents linked to applications |
| `Payment` | Simulated payment records |
| `License` | Issued learning and permanent licenses |
| `TestSlot` | Driving test slot bookings |
| `RTO` | Regional Transport Office locations |

## Installation & Setup

### Prerequisites
- Python 3.11 or higher
- [uv](https://github.com/astral-sh/uv) package manager (or pip)

### 1. Clone the repository

```bash
git clone https://github.com/vinitgirdhar/smart-dl-services.git
cd smart-dl-services
```

### 2. Install dependencies

Using `uv`:
```bash
uv sync
```

Or using `pip`:
```bash
pip install flask flask-sqlalchemy flask-wtf flask-login werkzeug sqlalchemy \
            gunicorn psycopg2-binary email-validator requests wtforms
```

### 3. Configure environment variables (optional)

| Variable | Default | Description |
|---|---|---|
| `SESSION_SECRET` | `dev-secret-key` | Flask session secret key |
| `DATABASE_URL` | `sqlite:///driving_license.db` | Database connection URL |

For production, set a strong `SESSION_SECRET` and configure a PostgreSQL `DATABASE_URL`.

### 4. Run the application

```bash
python main.py
```

The application will start on `http://0.0.0.0:5000`.

For production using Gunicorn:
```bash
gunicorn --bind 0.0.0.0:5000 main:app
```

### 5. (Optional) Seed additional RTOs

```bash
python scripts/add_rtos.py
```

This adds RTOs for Mumbai, Delhi, Bengaluru, Chennai, Kolkata, and Ahmedabad.

## Usage Guide

### Citizen Workflow

1. **Register** at `/register` with personal details (name, DOB, contact, address).
2. **Login** at `/login` with your username and password.
3. **Apply for Learning License** at `/learning-license`:
   - Fill in the application form
   - Upload ID proof, address proof, and passport photo
   - Complete payment (₹250 simulated)
   - Note your **Application ID** for future reference
4. **Apply for Driving License** at `/driving-license` (after learning license is approved):
   - Enter your Learning License Application ID
   - Select a nearby RTO on the map
   - Book a driving test slot
   - Complete payment (₹500 simulated)
5. **Renew License** at `/renew-license`:
   - Enter your existing driving license number
   - Complete payment (₹300 simulated)
6. **Change Details** at `/change-details`:
   - Enter your license number to fetch current details
   - Update address and/or contact information with supporting documents
7. **Check Status** at `/application-status` using an Application ID or License Number.

### Admin Workflow

1. **Login** at `/login` with credentials:
   - **Username:** `admin`
   - **Password:** `admin@123`
2. Access the **Admin Dashboard** at `/admin/dashboard`.
3. Navigate to specific application lists:
   - `/admin/learning-license`
   - `/admin/driving-license`
   - `/admin/renewal`
   - `/admin/change-details`
4. **Filter** applications by status and date range.
5. **Approve or Reject** applications using the action form. Rejection requires a reason.
6. **Manage Users** at `/admin/manage-users`.
7. **Manage RTOs** at `/admin/manage-rtos` (add new RTO offices).

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/geocode?pincode=<code>` | Geocode an Indian pincode using Nominatim |
| GET | `/api/rtos` | List all RTO offices as JSON |
| POST | `/api/chatbot` | Send a message to the rule-based chatbot |

### Chatbot Queries

The chatbot responds to keywords including: `learning license`, `driving license`, `renewal`, `change address`, `fees`, `documents`, `status`.

## Fee Structure

| Service | Fee |
|---|---|
| Learning License | ₹250 |
| Driving License | ₹500 |
| License Renewal | ₹300 |

## Application Status Flow

```
Pending → Verified (after payment) → Approved (by admin) → Issued
                                    → Rejected (by admin, with reason)
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

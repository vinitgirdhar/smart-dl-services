import sys
import os

# Add the current directory to the Python path
sys.path.append(os.getcwd())

from main import app
from app import db
from models import RTO

# Mumbai RTOs data
mumbai_rtos = [
    {
        'code': 'MH-01',
        'name': 'Tardeo RTO',
        'address': 'Old Bodyguard Lane, Tulsiwadi, Tardeo, Mumbai - 400034',
        'pincode': '400034',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'latitude': 18.9718,  # Approximate coordinates
        'longitude': 72.8191,
        'contact_numbers': '+91-22-24932337, +91-22-24944601, +91-22-24944602',
        'railway_line': 'South Mumbai (Central Line)'
    },
    {
        'code': 'MH-02',
        'name': 'Andheri RTO',
        'address': 'D/111, Ambivali Village, Versova Road, Near Manish Nagar, Andheri (W), Mumbai - 400053',
        'pincode': '400053',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'latitude': 19.1364,  # Approximate coordinates
        'longitude': 72.8296,
        'contact_numbers': '+91-22-26362252, +91-22-26366957, +91-22-26319821, +91-22-26323315',
        'railway_line': 'Bandra to Jogeshwari (Western Line)'
    },
    {
        'code': 'MH-03',
        'name': 'Wadala RTO',
        'address': 'B/2, 3rd Floor, Wadala Truck Terminal, Wadala Road, Mumbai - 400037',
        'pincode': '400037',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'latitude': 19.0176,  # Approximate coordinates
        'longitude': 72.8561,
        'contact_numbers': '+91-22-24036221, +91-22-24036479',
        'railway_line': 'Kurla to Mulund, Mankhurd (Harbour Line)'
    },
    {
        'code': 'MH-03',
        'name': 'Worli Deputy RTO',
        'address': '25/Sir Pochkhanwala Road, Worli, Mumbai - 400025',
        'pincode': '400025',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'latitude': 19.0178,  # Approximate coordinates
        'longitude': 72.8252,
        'contact_numbers': '+91-22-24935857',
        'railway_line': 'South Mumbai (Central Line)'
    },
    {
        'code': 'MH-47',
        'name': 'Dahisar Deputy RTO',
        'address': 'Wing-A Link Rd, Kandarpada Anand Park, Dahisar West, Near Borivali, Mumbai - 400068',
        'pincode': '400068',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'latitude': 19.2515,  # Approximate coordinates
        'longitude': 72.8535,
        'contact_numbers': '+91-22-26366957, +91-22-26362252, +91-22-26319821, +91-22-26323315',
        'railway_line': 'Goregaon to Dahisar (Western Line)'
    },
    # Adding more RTOs from across India for better coverage
    {
        'code': 'DL-01',
        'name': 'Delhi RTO - Sheikh Sarai',
        'address': 'Sheikh Sarai Phase-I, New Delhi - 110017',
        'pincode': '110017',
        'city': 'New Delhi',
        'state': 'Delhi',
        'latitude': 28.5385,
        'longitude': 77.2200,
        'contact_numbers': '+91-11-26012626',
        'railway_line': 'Delhi Metro Yellow Line'
    },
    {
        'code': 'KA-01',
        'name': 'Bangalore Central RTO',
        'address': 'Shanthinagar, Bengaluru - 560027',
        'pincode': '560027',
        'city': 'Bengaluru',
        'state': 'Karnataka',
        'latitude': 12.9555,
        'longitude': 77.5970,
        'contact_numbers': '+91-80-22210690',
        'railway_line': 'Bengaluru Metro Green Line'
    },
    {
        'code': 'TN-01',
        'name': 'Chennai Central RTO',
        'address': 'Ayanavaram, Chennai - 600023',
        'pincode': '600023',
        'city': 'Chennai',
        'state': 'Tamil Nadu',
        'latitude': 13.0827,
        'longitude': 80.2707,
        'contact_numbers': '+91-44-26749333',
        'railway_line': 'Chennai Central - Tambaram Line'
    },
    {
        'code': 'WB-01',
        'name': 'Kolkata RTO',
        'address': 'Alipore, Kolkata - 700027',
        'pincode': '700027',
        'city': 'Kolkata',
        'state': 'West Bengal',
        'latitude': 22.5376,
        'longitude': 88.3314,
        'contact_numbers': '+91-33-24790265',
        'railway_line': 'Kolkata Metro Line 1'
    },
    {
        'code': 'GJ-01',
        'name': 'Ahmedabad RTO',
        'address': 'Subhash Bridge, Ahmedabad - 380027',
        'pincode': '380027',
        'city': 'Ahmedabad',
        'state': 'Gujarat',
        'latitude': 23.0225,
        'longitude': 72.5714,
        'contact_numbers': '+91-79-27557038',
        'railway_line': 'Ahmedabad Metro Line 1'
    }
]

def add_rtos_to_database():
    with app.app_context():
        # Check if database already has these RTOs
        existing_rtos = RTO.query.all()
        existing_addresses = [rto.address for rto in existing_rtos]
        
        # Add RTOs that don't exist yet
        for rto_data in mumbai_rtos:
            if rto_data['address'] not in existing_addresses:
                rto = RTO(
                    name=rto_data['name'],
                    address=rto_data['address'],
                    pincode=rto_data['pincode'],
                    city=rto_data['city'],
                    state=rto_data['state'],
                    latitude=rto_data['latitude'],
                    longitude=rto_data['longitude']
                )
                db.session.add(rto)
                print(f"Adding RTO: {rto_data['name']}")
            else:
                print(f"RTO already exists: {rto_data['name']}")
        
        db.session.commit()
        print(f"Total RTOs in database: {RTO.query.count()}")

if __name__ == "__main__":
    add_rtos_to_database()
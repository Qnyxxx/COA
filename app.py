from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from functools import wraps
import json
from datetime import datetime
from config import *
from document_generator import generate_saaf_document, generate_74a_document

# ==========================================
# FLASK APP INITIALIZATION
# ==========================================

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
CORS(app)

# ==========================================
# AUTHENTICATION MIDDLEWARE
# ==========================================

def verify_token(f):
    """Decorator to verify Firebase token"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({"error": "No token provided"}), 401
        
        try:
            # Remove 'Bearer ' prefix if present
            if token.startswith('Bearer '):
                token = token[7:]
            
            # Verify the token with Firebase
            decoded_token = auth.verify_id_token(token)
            request.user_id = decoded_token['uid']
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": f"Token verification failed: {str(e)}"}), 401
    
    return decorated_function

# ==========================================
# AUTHENTICATION ENDPOINTS
# ==========================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register new user"""
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        
        if not all([email, password, name]):
            return jsonify({"error": "Missing required fields"}), 400
        
        result = create_user(email, name, password)
        
        if result['success']:
            log_audit_action(result['uid'], 'USER_REGISTRATION', f"User registered: {email}")
        
        return jsonify(result), 200 if result['success'] else 400
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user (token verification handled by frontend)"""
    try:
        data = request.json
        email = data.get('email')
        
        # This endpoint receives the email to validate
        # Token is generated and verified on frontend via Firebase
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        return jsonify({"message": "Use Firebase client SDK for authentication"}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
@verify_token
def logout():
    """Logout user"""
    try:
        log_audit_action(request.user_id, 'USER_LOGOUT', 'User logged out')
        return jsonify({"message": "Logged out successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/profile', methods=['GET'])
@verify_token
def get_profile():
    """Get current user profile"""
    try:
        user = get_user(request.user_id)
        if user:
            return jsonify(user), 200
        return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# OR FORMS ENDPOINTS
# ==========================================

@app.route('/api/or-forms', methods=['POST'])
@verify_token
def create_or_form():
    """Create new OR Form"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['formType', 'serialFrom', 'serialTo', 'amount', 'date', 'province', 'municipality']
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400
        
        # Check for serial number overlaps
        overlap_check = check_serial_overlap(
            data['serialFrom'], 
            data['serialTo'], 
            data['municipality']
        )
        
        if overlap_check['hasOverlap']:
            return jsonify({"error": f"Serial number range overlaps with existing range: {overlap_check['existingRange']}"}), 409
        
        result = save_or_form(data, request.user_id)
        
        if result['success']:
            log_audit_action(
                request.user_id,
                'CREATE_OR_FORM',
                f"Created OR Form: {data['formType']} ({data['serialFrom']}-{data['serialTo']})"
            )
            # Trigger auto-recalculation
            recalculate_saaf_and_74a(data['municipality'], datetime.fromisoformat(data['date']).year)
        
        return jsonify(result), 201 if result['success'] else 400
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/or-forms', methods=['GET'])
@verify_token
def list_or_forms():
    """List OR Forms (recent 20)"""
    try:
        location = request.args.get('location')
        form_type = request.args.get('formType')
        
        filters = {}
        if location:
            filters['location'] = location
        if form_type:
            filters['form_type'] = form_type
        
        forms = get_or_forms(filters)
        return jsonify({"forms": forms, "count": len(forms)}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/or-forms/<form_id>', methods=['GET'])
@verify_token
def get_or_form(form_id):
    """Get specific OR Form"""
    try:
        doc = db_client.collection(COLLECTIONS["or_forms"]).document(form_id).get()
        if doc.exists:
            form = doc.to_dict()
            form['id'] = doc.id
            return jsonify(form), 200
        return jsonify({"error": "Form not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/or-forms/<form_id>', methods=['PUT'])
@verify_token
def update_or_form_endpoint(form_id):
    """Update OR Form"""
    try:
        data = request.json
        
        # Check for serial number overlaps (excluding current form)
        if 'serialFrom' in data and 'serialTo' in data:
            overlap_check = check_serial_overlap(
                data['serialFrom'],
                data['serialTo'],
                data.get('municipality'),
                exclude_id=form_id
            )
            
            if overlap_check['hasOverlap']:
                return jsonify({"error": f"Serial number range overlaps: {overlap_check['existingRange']}"}), 409
        
        result = update_or_form(form_id, data, request.user_id)
        
        if result['success']:
            log_audit_action(request.user_id, 'UPDATE_OR_FORM', f"Updated form: {form_id}")
            # Get the form to find municipality and year for recalc
            form = get_or_form(form_id)
            if form:
                recalculate_saaf_and_74a(form[1].json['municipality'], datetime.now().year)
        
        return jsonify(result), 200 if result['success'] else 400
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/or-forms/<form_id>', methods=['DELETE'])
@verify_token
def delete_or_form_endpoint(form_id):
    """Delete OR Form"""
    try:
        result = delete_or_form(form_id)
        
        if result['success']:
            log_audit_action(request.user_id, 'DELETE_OR_FORM', f"Deleted form: {form_id}")
        
        return jsonify(result), 200 if result['success'] else 400
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# SAAF ENDPOINTS
# ==========================================

@app.route('/api/saaf', methods=['GET'])
@verify_token
def get_saaf():
    """Get SAAF data for year and location"""
    try:
        year = request.args.get('year', datetime.now().year, type=int)
        location = request.args.get('location')
        
        data = get_saaf_data(year, location)
        return jsonify({"saafData": data}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/saaf/export', methods=['POST'])
@verify_token
def export_saaf():
    """Export SAAF as Word document"""
    try:
        data = request.json
        year = data.get('year', datetime.now().year)
        location = data.get('location')
        
        saaf_data = get_saaf_data(year, location)
        
        # Generate Word document
        doc_file = generate_saaf_document(saaf_data, year, location)
        
        log_audit_action(request.user_id, 'EXPORT_SAAF', f"Exported SAAF: {location} - {year}")
        
        return send_file(doc_file, as_attachment=True, download_name=f"SAAF_{location}_{year}.docx")
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# 74A ENDPOINTS
# ==========================================

@app.route('/api/74a', methods=['GET'])
@verify_token
def get_74a():
    """Get 74A data for year and location"""
    try:
        year = request.args.get('year', datetime.now().year, type=int)
        location = request.args.get('location')
        
        data = get_74a_data(year, location)
        return jsonify({"data74a": data}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/74a/export', methods=['POST'])
@verify_token
def export_74a():
    """Export 74A as Word document"""
    try:
        data = request.json
        year = data.get('year', datetime.now().year)
        location = data.get('location')
        
        data_74a = get_74a_data(year, location)
        
        # Generate Word document
        doc_file = generate_74a_document(data_74a, year, location)
        
        log_audit_action(request.user_id, 'EXPORT_74A', f"Exported 74A: {location} - {year}")
        
        return send_file(doc_file, as_attachment=True, download_name=f"74A_{location}_{year}.docx")
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# LOCATION ENDPOINTS
# ==========================================

@app.route('/api/locations/municipalities', methods=['GET'])
@verify_token
def get_municipalities_endpoint():
    """Get list of municipalities"""
    try:
        municipalities = get_municipalities()
        return jsonify({"municipalities": municipalities}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def check_serial_overlap(serial_from, serial_to, location, exclude_id=None):
    """Check if serial number range overlaps with existing ranges"""
    try:
        query = db_client.collection(COLLECTIONS["or_forms"]).where("municipality", "==", location)
        docs = query.stream()
        
        for doc in docs:
            if exclude_id and doc.id == exclude_id:
                continue
            
            form = doc.to_dict()
            existing_from = int(form.get('serialFrom', 0))
            existing_to = int(form.get('serialTo', 0))
            
            # Check for overlap
            if not (int(serial_to) < existing_from or int(serial_from) > existing_to):
                return {
                    "hasOverlap": True,
                    "existingRange": f"{existing_from}-{existing_to}"
                }
        
        return {"hasOverlap": False}
    except Exception as e:
        print(f"Error checking overlap: {e}")
        return {"hasOverlap": False}

def recalculate_saaf_and_74a(location, year):
    """Recalculate SAAF and 74A data when OR Forms change"""
    try:
        # Get all OR forms for this location and year
        query = db_client.collection(COLLECTIONS["or_forms"]).where("municipality", "==", location)
        docs = query.stream()
        
        forms = []
        for doc in docs:
            form = doc.to_dict()
            form_year = datetime.fromisoformat(form['date']).year
            if form_year == year:
                forms.append(form)
        
        # Recalculate SAAF
        calculate_saaf_entries(forms, location, year)
        
        # Recalculate 74A
        calculate_74a_entries(forms, location, year)
        
    except Exception as e:
        print(f"Error recalculating SAAF and 74A: {e}")

def calculate_saaf_entries(forms, location, year):
    """Calculate SAAF entries from OR Forms"""
    try:
        if not forms:
            return

        # Group forms by type
        forms_by_type = {}
        for form in forms:
            form_type = form.get('formType')
            if form_type not in forms_by_type:
                forms_by_type[form_type] = []
            forms_by_type[form_type].append(form)

        # Create SAAF entries for each form type
        for form_type, form_list in forms_by_type.items():
            # For each form type, create a SAAF entry
            balance_ranges = [f for f in form_list if 'balance' in str(f).lower()]
            received_ranges = [f for f in form_list if 'received' in str(f).lower()]
            issued_ranges = [f for f in form_list if 'issued' in str(f).lower()]

            # Create entry
            saaf_entry = {
                'formType': form_type,
                'balanceRange': f"{form_list[0]['serialFrom']}-{form_list[0]['serialTo']}" if form_list else "",
                'balanceQty': len(form_list),
                'location': location,
                'year': year,
                'createdAt': datetime.now().isoformat()
            }

            # Calculate balance of accountability
            # Logic: Balance - Issued OR Received - Issued
            total_issued_qty = len(issued_ranges)
            total_received_qty = len(received_ranges)
            total_balance_qty = len(balance_ranges)

            if total_balance_qty > 0 and total_issued_qty > 0:
                saaf_entry['balanceOfAccountability'] = total_balance_qty - total_issued_qty
            elif total_received_qty > 0 and total_issued_qty > 0:
                saaf_entry['balanceOfAccountability'] = total_received_qty - total_issued_qty
            else:
                saaf_entry['balanceOfAccountability'] = 0

            # Save to database
            db_client.collection(COLLECTIONS["saaf_data"]).document().set(saaf_entry)

    except Exception as e:
        print(f"Error calculating SAAF entries: {e}")

def calculate_74a_entries(forms, location, year):
    """Calculate 74A entries from OR Forms"""
    try:
        if not forms:
            return

        # Group by month
        monthly_totals = {}
        months_list = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ]

        for form in forms:
            try:
                form_date = datetime.fromisoformat(form['date'])
                month_name = months_list[form_date.month - 1]
                amount = float(form.get('amount', 0))

                if month_name not in monthly_totals:
                    monthly_totals[month_name] = 0

                monthly_totals[month_name] += amount
            except Exception as e:
                print(f"Error processing form date: {e}")
                continue

        # Create 74A entries for each month
        for month_name, total_amount in monthly_totals.items():
            data_74a_entry = {
                'year': year,
                'month': f"{month_name}",
                'cashInLocalTreasuryGF': total_amount,
                'location': location,
                'createdAt': datetime.now().isoformat()
            }

            # Save or update entry
            # Check if entry exists
            existing = db_client.collection(COLLECTIONS["74a_data"]).where(
                "year", "==", year
            ).where(
                "month", "==", month_name
            ).where(
                "location", "==", location
            ).stream()

            found = False
            for doc in existing:
                # Update existing entry
                doc.reference.update(data_74a_entry)
                found = True
                break

            if not found:
                # Create new entry
                db_client.collection(COLLECTIONS["74a_data"]).document().set(data_74a_entry)

    except Exception as e:
        print(f"Error calculating 74A entries: {e}")

# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500

# ==========================================
# HEALTH CHECK
# ==========================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "running", "timestamp": datetime.now().isoformat()}), 200

# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == '__main__':
    # Initialize location data (run once)
    initialize_location_data()
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║     COMMISSION ON AUDIT - Cash Examination System          ║
    ║                 Backend Server Running                      ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

import firebase_admin
from firebase_admin import credentials, db, auth
from firebase_admin import firestore
import os
from datetime import datetime

# ==========================================
# FIREBASE SETUP INSTRUCTIONS
# ==========================================
# 1. Go to Firebase Console (https://console.firebase.google.com)
# 2. Create a new project named "CoA-Auditing-System"
# 3. Enable Firestore Database (in test mode for development)
# 4. Enable Authentication (Email/Password)
# 5. Download Service Account Key JSON
# 6. Place the JSON file in the project root folder
# 7. Update the path below to point to your JSON file
# ==========================================

# Initialize Firebase (Update path to your service account key)
try:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    db_client = firestore.client()
    print("✅ Firebase initialized successfully")
except Exception as e:
    print(f"❌ Firebase initialization error: {e}")
    print("Please ensure serviceAccountKey.json is in the project root")

# ==========================================
# DATABASE COLLECTIONS & STRUCTURE
# ==========================================

COLLECTIONS = {
    "users": "users",
    "or_forms": "or_forms",
    "saaf_data": "saaf_data",
    "74a_data": "data_74a",
    "locations": "locations",
    "audit_logs": "audit_logs"
}

# ==========================================
# FIRESTORE HELPER FUNCTIONS
# ==========================================

def get_db():
    """Get Firestore client instance"""
    return db_client

def create_user(email, name, password):
    """Create new user in Firebase Auth and Firestore"""
    try:
        user = auth.create_user(email=email, password=password)
        
        # Add user document to Firestore
        db_client.collection(COLLECTIONS["users"]).document(user.uid).set({
            "uid": user.uid,
            "email": email,
            "name": name,
            "role": "editor",  # All users are editors
            "createdAt": datetime.now().isoformat(),
            "lastLogin": None,
            "isActive": True
        })
        
        return {"success": True, "uid": user.uid, "message": "User created successfully"}
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_user(uid):
    """Get user from Firestore"""
    try:
        doc = db_client.collection(COLLECTIONS["users"]).document(uid).get()
        if doc.exists:
            return doc.to_dict()
        return None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

def save_or_form(form_data, user_id):
    """Save OR Form to Firestore"""
    try:
        form_data["createdBy"] = user_id
        form_data["createdAt"] = datetime.now().isoformat()
        form_data["lastModifiedBy"] = user_id
        form_data["lastModifiedAt"] = datetime.now().isoformat()
        
        doc_ref = db_client.collection(COLLECTIONS["or_forms"]).document()
        doc_ref.set(form_data)
        
        return {"success": True, "id": doc_ref.id, "message": "Form saved successfully"}
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_or_forms(filters=None):
    """Get OR Forms with optional filters"""
    try:
        query = db_client.collection(COLLECTIONS["or_forms"])
        
        if filters:
            if "location" in filters:
                query = query.where("municipality", "==", filters["location"])
            if "form_type" in filters:
                query = query.where("formType", "==", filters["form_type"])
        
        # Get last 20, newest first
        docs = query.order_by("createdAt", direction=firestore.Query.DESCENDING).limit(20).stream()
        
        forms = []
        for doc in docs:
            form = doc.to_dict()
            form["id"] = doc.id
            forms.append(form)
        
        return forms
    except Exception as e:
        print(f"Error getting OR forms: {e}")
        return []

def update_or_form(form_id, form_data, user_id):
    """Update existing OR Form"""
    try:
        form_data["lastModifiedBy"] = user_id
        form_data["lastModifiedAt"] = datetime.now().isoformat()
        
        db_client.collection(COLLECTIONS["or_forms"]).document(form_id).update(form_data)
        
        return {"success": True, "message": "Form updated successfully"}
    except Exception as e:
        return {"success": False, "message": str(e)}

def delete_or_form(form_id):
    """Delete OR Form"""
    try:
        db_client.collection(COLLECTIONS["or_forms"]).document(form_id).delete()
        return {"success": True, "message": "Form deleted successfully"}
    except Exception as e:
        return {"success": False, "message": str(e)}

def save_saaf_data(saaf_data, user_id):
    """Save or update SAAF calculated data"""
    try:
        saaf_data["lastModifiedBy"] = user_id
        saaf_data["lastModifiedAt"] = datetime.now().isoformat()
        
        db_client.collection(COLLECTIONS["saaf_data"]).document().set(saaf_data)
        
        return {"success": True, "message": "SAAF data saved"}
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_saaf_data(year, location=None):
    """Get SAAF data for specific year and location"""
    try:
        query = db_client.collection(COLLECTIONS["saaf_data"]).where("year", "==", year)
        
        if location:
            query = query.where("location", "==", location)
        
        docs = query.stream()
        
        saaf_entries = []
        for doc in docs:
            entry = doc.to_dict()
            entry["id"] = doc.id
            saaf_entries.append(entry)
        
        return saaf_entries
    except Exception as e:
        print(f"Error getting SAAF data: {e}")
        return []

def save_74a_data(data_74a, user_id):
    """Save or update 74A calculated data"""
    try:
        data_74a["lastModifiedBy"] = user_id
        data_74a["lastModifiedAt"] = datetime.now().isoformat()
        
        db_client.collection(COLLECTIONS["74a_data"]).document().set(data_74a)
        
        return {"success": True, "message": "74A data saved"}
    except Exception as e:
        return {"success": False, "message": str(e)}

def get_74a_data(year, location=None):
    """Get 74A data for specific year and location"""
    try:
        query = db_client.collection(COLLECTIONS["74a_data"]).where("year", "==", year)
        
        if location:
            query = query.where("location", "==", location)
        
        docs = query.stream()
        
        data_74a_entries = []
        for doc in docs:
            entry = doc.to_dict()
            entry["id"] = doc.id
            data_74a_entries.append(entry)
        
        return data_74a_entries
    except Exception as e:
        print(f"Error getting 74A data: {e}")
        return []

def log_audit_action(user_id, action, details):
    """Log audit trail for actions"""
    try:
        db_client.collection(COLLECTIONS["audit_logs"]).document().set({
            "userId": user_id,
            "action": action,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        print(f"Error logging action: {e}")

def initialize_location_data():
    """Initialize location reference data in Firestore (run once)"""
    try:
        ilocos_norte = {
            "province": "Ilocos Norte",
            "municipalities": [
                "Adams", "Bacarra", "Badoc", "Banna", "Bangui", "Batac", 
                "Burgos", "Currimao", "Dingras", "Laoag", "Nueva Era", 
                "Paoay", "Pasuquin", "Piddig", "Pinili", "San Fernando", 
                "San Nicolas", "Sarrat", "Sinait", "Solsona", "Sugpon", 
                "Vintar", "Vigan"
            ]
        }
        
        db_client.collection(COLLECTIONS["locations"]).document("ilocos_norte").set(ilocos_norte)
        print("✅ Location data initialized")
    except Exception as e:
        print(f"Error initializing locations: {e}")

def get_municipalities():
    """Get list of municipalities in Ilocos Norte"""
    try:
        doc = db_client.collection(COLLECTIONS["locations"]).document("ilocos_norte").get()
        if doc.exists:
            return sorted(doc.to_dict().get("municipalities", []))
        return []
    except Exception as e:
        print(f"Error getting municipalities: {e}")
        return []

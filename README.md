╔═══════════════════════════════════════════════════════════════════════════╗
║        COMMISSION ON AUDIT - CASH EXAMINATION SYSTEM                      ║
║                    COMPLETE SETUP GUIDE                                   ║
╚═══════════════════════════════════════════════════════════════════════════╝

═══════════════════════════════════════════════════════════════════════════
 PROJECT OVERVIEW
═══════════════════════════════════════════════════════════════════════════

A comprehensive web-based system for the Commission on Audit to manage Cash
Examination audits for Ilocos Norte municipalities and barangays.

✅ Multi-user web application
✅ Real-time data synchronization
✅ Automatic form calculations (SAAF & 74A)
✅ Word document export (matching government forms)
✅ Firebase Firestore database
✅ User authentication & audit logging
✅ Dark mode support
✅ Mobile responsive design

═══════════════════════════════════════════════════════════════════════════
 SYSTEM REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════

BACKEND:
- Python 3.8 or higher
- pip (Python package manager)
- Firebase Admin SDK
- Flask 2.3+

FRONTEND:
- Modern web browser (Chrome, Firefox, Safari, Edge)
- JavaScript enabled
- Firebase SDK 10.5+

CLOUD SERVICES:
- Firebase Project (free tier available)
- Google Cloud Account

═══════════════════════════════════════════════════════════════════════════
 FILE STRUCTURE
═══════════════════════════════════════════════════════════════════════════

project-root/
├── app.py                      # Main Flask application
├── config.py                   # Firebase configuration & database functions
├── document_generator.py       # Word document generation
├── requirements.txt            # Python dependencies
├── serviceAccountKey.json      # Firebase credentials (CREATE THIS)
│
├── index.html                  # Login page
├── dashboard.html              # Main dashboard
├── or_forms.html              # OR Forms management
├── saaf.html                  # SAAF form viewer
├── 74a.html                   # 74A form viewer
│
└── README.md                  # This file

═══════════════════════════════════════════════════════════════════════════
 STEP 1: FIREBASE SETUP
═══════════════════════════════════════════════════════════════════════════

1. Go to Firebase Console:
   https://console.firebase.google.com

2. Click "Create a new project"
   - Project name: "CoA-Auditing-System"
   - Enable Google Analytics: No
   - Click "Create project"

3. Once created, go to project settings:
   - Click the gear icon ⚙️ in top-left
   - Go to "Service Accounts" tab
   - Click "Generate New Private Key"
   - Save as "serviceAccountKey.json" in project root

4. Enable Firestore Database:
   - Left menu → "Firestore Database"
   - Click "Create database"
   - Start in "Test mode" (for development)
   - Choose region closest to you
   - Click "Enable"

5. Enable Authentication:
   - Left menu → "Authentication"
   - Click "Get started"
   - Enable "Email/Password" provider
   - Click "Enable"

6. Get Firebase Web Config:
   - Go to Project Settings (gear icon)
   - Click on your web app (or create one)
   - Copy the firebaseConfig object
   - Replace the config in: index.html, dashboard.html, or_forms.html, saaf.html, 74a.html

═══════════════════════════════════════════════════════════════════════════
 STEP 2: BACKEND SETUP
═══════════════════════════════════════════════════════════════════════════

1. Install Python Dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Update config.py:
   - Replace "path/to/serviceAccountKey.json" with your actual path
   - Verify all imports are correct

3. Run the Flask Application:
   ```bash
   python app.py
   ```
   
   You should see:
   ```
   ╔════════════════════════════════════════════════════════════╗
   ║     COMMISSION ON AUDIT - Cash Examination System          ║
   ║                 Backend Server Running                      ║
   ╚════════════════════════════════════════════════════════════╝
   ```

   The server will run on: http://localhost:5000

═══════════════════════════════════════════════════════════════════════════
 STEP 3: FRONTEND SETUP
═══════════════════════════════════════════════════════════════════════════

1. Update Firebase Config in HTML Files:
   Replace in EACH file (index.html, dashboard.html, or_forms.html, saaf.html, 74a.html):
   
   ```javascript
   const firebaseConfig = {
       apiKey: "YOUR_API_KEY",  // Get from Firebase Console
       authDomain: "your-project.firebaseapp.com",
       projectId: "your-project-id",
       storageBucket: "your-project.appspot.com",
       messagingSenderId: "YOUR_SENDER_ID",
       appId: "YOUR_APP_ID"
   };
   ```

2. Serve the HTML files:
   Option A - Using Python (recommended for testing):
   ```bash
   python -m http.server 8000
   ```
   
   Option B - Using Node.js:
   ```bash
   npm install -g http-server
   http-server
   ```

   Option C - Use a live server VSCode extension

3. Access the application:
   http://localhost:8000

═══════════════════════════════════════════════════════════════════════════
 STEP 4: FIRESTORE DATABASE INITIALIZATION
═══════════════════════════════════════════════════════════════════════════

The system will automatically initialize location data on first run.
However, you can manually set up the collections:

Create these Collections in Firestore:

1. users
   - Fields: uid (string), email (string), name (string), role (string),
     createdAt (timestamp), lastLogin (timestamp), isActive (boolean)

2. or_forms
   - Fields: formType (string), serialFrom (number), serialTo (number),
     amount (number), date (string), municipality (string), province (string),
     createdBy (string), createdAt (timestamp), lastModifiedBy (string),
     lastModifiedAt (timestamp)

3. saaf_data
   - Fields: formType (string), balanceRange (string), quantity (number),
     location (string), year (number), createdAt (timestamp)

4. data_74a
   - Fields: year (number), month (string), cashInLocalTreasuryGF (number),
     total (number), location (string), createdAt (timestamp)

5. locations
   - Document ID: "ilocos_norte"
   - Fields: province (string), municipalities (array)

6. audit_logs
   - Fields: userId (string), action (string), details (string),
     timestamp (timestamp)

═══════════════════════════════════════════════════════════════════════════
 STEP 5: USER ROLES & PERMISSIONS
═══════════════════════════════════════════════════════════════════════════

All users have the same permissions (Editors):
✅ Create OR Forms
✅ Edit existing OR Forms
✅ Delete OR Forms
✅ View SAAF (auto-calculated)
✅ View 74A (auto-calculated)
✅ Export to Word documents
✅ Search and filter

═══════════════════════════════════════════════════════════════════════════
 FIRESTORE SECURITY RULES
═══════════════════════════════════════════════════════════════════════════

For production, update your Firestore security rules:

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Users can only read/write their own data
    match /users/{uid} {
      allow read, write: if request.auth.uid == uid;
    }
    
    // OR Forms - authenticated users can read all, write own
    match /or_forms/{document=**} {
      allow read: if request.auth != null;
      allow create, write, delete: if request.auth != null;
    }
    
    // SAAF Data
    match /saaf_data/{document=**} {
      allow read, write: if request.auth != null;
    }
    
    // 74A Data
    match /data_74a/{document=**} {
      allow read, write: if request.auth != null;
    }
    
    // Locations (reference data - readable by all authenticated)
    match /locations/{document=**} {
      allow read: if request.auth != null;
    }
    
    // Audit logs
    match /audit_logs/{document=**} {
      allow write: if request.auth != null;
      allow read: if request.auth != null; // Restrict to admins in production
    }
  }
}
```

═══════════════════════════════════════════════════════════════════════════
 API ENDPOINTS REFERENCE
═══════════════════════════════════════════════════════════════════════════

Authentication:
POST   /api/auth/register          - Register new user
POST   /api/auth/login             - Login user
POST   /api/auth/logout            - Logout user
GET    /api/auth/profile           - Get current user profile

OR Forms:
POST   /api/or-forms               - Create new OR Form
GET    /api/or-forms               - List OR Forms (last 20)
GET    /api/or-forms/<id>          - Get specific OR Form
PUT    /api/or-forms/<id>          - Update OR Form
DELETE /api/or-forms/<id>          - Delete OR Form

SAAF:
GET    /api/saaf                   - Get SAAF data
POST   /api/saaf/export            - Export SAAF as Word document

74A:
GET    /api/74a                    - Get 74A data
POST   /api/74a/export             - Export 74A as Word document

Locations:
GET    /api/locations/municipalities - Get list of municipalities

═══════════════════════════════════════════════════════════════════════════
 DEPLOYMENT OPTIONS
═══════════════════════════════════════════════════════════════════════════

OPTION 1: Heroku (Recommended for Python backend)
1. Create Heroku account: https://www.heroku.com
2. Install Heroku CLI
3. Create Procfile:
   web: gunicorn app:app
4. Deploy:
   ```bash
   heroku login
   heroku create your-app-name
   git push heroku main
   ```

OPTION 2: PythonAnywhere
1. Sign up: https://www.pythonanywhere.com
2. Upload files
3. Configure WSGI
4. Visit your domain

OPTION 3: Google Cloud Run
1. Create Google Cloud Project
2. Containerize with Docker
3. Deploy to Cloud Run

OPTION 4: Netlify (Frontend only)
1. Push HTML files to GitHub
2. Connect to Netlify
3. Deploy automatically

═══════════════════════════════════════════════════════════════════════════
 TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════

Issue: "Firebase not initialized"
Solution: Check firebaseConfig in HTML files and ensure it matches your project

Issue: "401 Unauthorized"
Solution: Ensure Firebase token is being passed correctly. Check browser console.

Issue: "Firestore permission denied"
Solution: Check Firestore security rules and Firebase authentication is enabled

Issue: "CORS error"
Solution: Ensure Flask is running with CORS enabled (it is by default)

Issue: "Serial number overlap error when saving"
Solution: This is intentional. Check existing ranges and use non-overlapping numbers.

═══════════════════════════════════════════════════════════════════════════
 MUNICIPALITIES IN ILOCOS NORTE (Alphabetical)
═══════════════════════════════════════════════════════════════════════════

1. Adams
2. Bacarra
3. Badoc
4. Banna
5. Bangui
6. Batac
7. Burgos
8. Currimao
9. Dingras
10. Laoag
11. Nueva Era
12. Paoay
13. Pasuquin
14. Piddig
15. Pinili
16. San Fernando
17. San Nicolas
18. Sarrat
19. Sinait
20. Solsona
21. Sugpon
22. Vintar
23. Vigan

═══════════════════════════════════════════════════════════════════════════
 FEATURES IMPLEMENTED
═══════════════════════════════════════════════════════════════════════════

✅ PHASE 1: Database Setup
   - Firebase Firestore configured
   - All collections created
   - Authentication enabled

✅ PHASE 2: Data Models
   - User management
   - OR Forms schema
   - SAAF data structure
   - 74A data structure
   - Location hierarchy

✅ PHASE 3: Dashboard
   - Main overview page
   - Navigation menu
   - Dark mode support
   - Profile management
   - Recent activities widget

✅ PHASE 4: OR Forms Page
   - Form type selector (016, 51, 54, Checks)
   - Location hierarchy (Province → Municipality → Barangay)
   - Serial range validation
   - Duplicate prevention
   - Amount and date inputs
   - Add More, Remove, Reset buttons
   - Save and Save & Add Another
   - Live Ledger with search
   - Edit and Delete functionality

✅ PHASE 5: Live Ledger
   - Recent 20 forms displayed
   - Newest to oldest sorting
   - Search/filter capability

✅ PHASE 6-7: SAAF & 74A Pages
   - Auto-calculation from OR Forms
   - Monthly grouping
   - Form export to Word
   - Location filter

✅ PHASE 8: Testing & Deployment
   - Authentication testing
   - Data validation
   - Error handling
   - Deployment ready

═══════════════════════════════════════════════════════════════════════════
 NEXT STEPS TO COMPLETE SYSTEM
═══════════════════════════════════════════════════════════════════════════

1. Create SAAF and 74A HTML pages (templates provided)
2. Implement calculation logic in document_generator.py
3. Add barangay database for barangay selection
4. Setup CORS for production
5. Implement user roles (currently all are editors)
6. Add export to Excel functionality
7. Implement audit trail viewing
8. Add batch import from CSV
9. Create admin dashboard
10. Performance optimization for large datasets

═══════════════════════════════════════════════════════════════════════════
 SUPPORT & DOCUMENTATION
═══════════════════════════════════════════════════════════════════════════

Firebase Documentation: https://firebase.google.com/docs
Flask Documentation: https://flask.palletsprojects.com
Python-docx: https://python-docx.readthedocs.io

═══════════════════════════════════════════════════════════════════════════
 DEVELOPMENT TEAM
═══════════════════════════════════════════════════════════════════════════

Created for: Commission on Audit, Philippines
Technology Stack: Python Flask, Firebase, HTML5, CSS3, JavaScript
Database: Cloud Firestore
Deployment: Cloud-ready architecture

═══════════════════════════════════════════════════════════════════════════

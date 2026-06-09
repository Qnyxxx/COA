╔═══════════════════════════════════════════════════════════════════════════╗
║            QUICK START GUIDE - 5 MINUTE SETUP                            ║
║        Commission on Audit Cash Examination System                         ║
╚═══════════════════════════════════════════════════════════════════════════╝

═══════════════════════════════════════════════════════════════════════════
 PREREQUISITES (Before You Start)
═══════════════════════════════════════════════════════════════════════════

✅ Download and install Python 3.8+ from python.org
✅ Create a Google account (for Firebase)
✅ Have a text editor ready (VS Code recommended)
✅ Internet connection

═══════════════════════════════════════════════════════════════════════════
 IMMEDIATE STEPS (Do This First!)
═══════════════════════════════════════════════════════════════════════════

STEP 1: CREATE FIREBASE PROJECT (2 minutes)
────────────────────────────────────────────

1. Go to: https://console.firebase.google.com
2. Click "Add project"
3. Project name: "CoA-Auditing-System"
4. Uncheck "Enable Google Analytics"
5. Click "Create project"
6. Wait for it to load (might take 1 minute)

✅ DONE! Your Firebase project is created.

STEP 2: GENERATE SERVICE ACCOUNT KEY (2 minutes)
────────────────────────────────────────────────

1. In Firebase Console, click the ⚙️ gear icon (top-left)
2. Click "Service Accounts" tab
3. Click blue "Generate New Private Key" button
4. A JSON file will download → Save it as "serviceAccountKey.json"
5. Move this file to your project root folder

✅ DONE! You have your Firebase credentials.

STEP 3: ENABLE FIREBASE SERVICES (1 minute)
─────────────────────────────────────────────

In Firebase Console:

1. Left menu → "Firestore Database"
   - Click "Create database"
   - Start in "Test mode"
   - Select nearest location
   - Click "Enable"

2. Left menu → "Authentication"
   - Click "Get started"
   - Enable "Email/Password"
   - Click "Enable"

✅ DONE! Firebase is configured.

STEP 4: GET FIREBASE WEB CONFIG (1 minute)
────────────────────────────────────────────

1. Go to Project Settings (gear icon)
2. Scroll down to "Your apps" section
3. Look for your app (or create a web app if needed)
4. Copy the firebaseConfig object:

```javascript
const firebaseConfig = {
    apiKey: "YOUR_API_KEY",
    authDomain: "your-project.firebaseapp.com",
    projectId: "your-project-id",
    storageBucket: "your-project.appspot.com",
    messagingSenderId: "YOUR_SENDER_ID",
    appId: "YOUR_APP_ID"
};
```

5. UPDATE THIS CONFIG IN ALL HTML FILES:
   - index.html (line ~167)
   - dashboard.html (line ~560)
   - or_forms.html (line ~1100)
   - saaf.html (line ~450)
   - 74a.html (line ~450)

✅ DONE! Firebase is connected to your frontend.

═══════════════════════════════════════════════════════════════════════════
 INSTALL & RUN THE BACKEND
═══════════════════════════════════════════════════════════════════════════

1. Open Command Prompt / Terminal in your project folder

2. Install Python packages:
   pip install -r requirements.txt

3. Start the backend server:
   python app.py

   You should see:
   ╔════════════════════════════════════════════════════════════╗
   ║     COMMISSION ON AUDIT - Cash Examination System          ║
   ║                 Backend Server Running                      ║
   ╚════════════════════════════════════════════════════════════╝

✅ DONE! Backend is running on http://localhost:5000

═══════════════════════════════════════════════════════════════════════════
 RUN THE FRONTEND
═══════════════════════════════════════════════════════════════════════════

OPTION A: Simple Python Server (Recommended)

1. Open another Command Prompt / Terminal (keep backend running in first one)

2. Navigate to your project folder

3. Run:
   python -m http.server 8000

4. Open your browser: http://localhost:8000

5. Click on "index.html" to start

✅ DONE! Frontend is running

OPTION B: Live Server (If using VS Code)

1. Install extension: "Live Server" by Ritwick Dey
2. Right-click on index.html
3. Click "Open with Live Server"
4. Browser opens automatically

═══════════════════════════════════════════════════════════════════════════
 FIRST TIME USER WALKTHROUGH
═══════════════════════════════════════════════════════════════════════════

1. You'll see the LOGIN PAGE
   - This is index.html
   - Click "Register" to create your first account
   - Email: any email (e.g., test@example.com)
   - Password: at least 6 characters
   - Name: Your name
   - Click "Create Account"

2. You'll be redirected to DASHBOARD
   - This shows overview of your system
   - Three main cards: OR Forms, SAAF, 74A
   - Dark mode toggle in top-right

3. Go to OR FORMS page (left menu)
   - Create your first Official Receipt Form
   - Select Form Type (016, 51, 54, or Checks)
   - Select Location (Ilocos Norte → Municipality)
   - Enter Serial Range (e.g., From: 1, To: 100)
   - Enter Amount (e.g., 5000.00)
   - Select Date
   - Click "Save"

4. Go to SAAF page
   - Auto-calculated from your OR Forms
   - Shows accountability summary

5. Go to 74A page
   - Auto-calculated cash examination data
   - Shows monthly breakdown

═══════════════════════════════════════════════════════════════════════════
 COMMON ISSUES & FIXES
═══════════════════════════════════════════════════════════════════════════

Problem: "serviceAccountKey.json not found"
Solution: 
- Make sure the JSON file is in your project root folder
- Check the path in config.py matches your file location

Problem: "ModuleNotFoundError: No module named 'firebase_admin'"
Solution:
- Run: pip install -r requirements.txt
- Make sure you're in the right folder

Problem: "CORS error" or "Failed to load data"
Solution:
- Check if backend (localhost:5000) is running
- Check browser console for errors
- Make sure Firebase credentials are correct

Problem: "Firebase config is not defined"
Solution:
- Make sure firebaseConfig is pasted into each HTML file
- Check that all values (apiKey, projectId, etc.) are filled
- Don't leave "YOUR_API_KEY" unchanged

Problem: "Serial number overlap" error
Solution:
- This is INTENTIONAL - the system prevents duplicate ranges
- Check existing forms and use a different range
- Example: If 1-50 exists, use 51-100

═══════════════════════════════════════════════════════════════════════════
 TESTING THE SYSTEM
═══════════════════════════════════════════════════════════════════════════

Create a test OR Form with this data:
- Form Type: 016
- Location: Adams (municipality)
- Serial From: 1
- Serial To: 50
- Amount: 5000.00
- Date: Today

Then:
✅ Check if it appears in Live Ledger
✅ Click Edit to modify it
✅ Click Delete to remove it
✅ Create another form with different serial range
✅ Go to SAAF and see data auto-populate
✅ Go to 74A and see amounts calculated
✅ Try exporting as Word document

═══════════════════════════════════════════════════════════════════════════
 NEXT STEPS (After Initial Setup)
═══════════════════════════════════════════════════════════════════════════

1. Add your team members as users (they register their own accounts)

2. Create OR Forms for your monthly receipts

3. Export SAAF and 74A forms monthly for audits

4. Deploy to production:
   - Backend: Heroku, PythonAnywhere, or Google Cloud
   - Frontend: Netlify, Vercel, or same server as backend

5. Add more features:
   - Barangay selection with database
   - Import from CSV/Excel
   - Admin dashboard
   - User role management

═══════════════════════════════════════════════════════════════════════════
 DEPLOYMENT CHECKLIST
═══════════════════════════════════════════════════════════════════════════

Before going LIVE:

☐ Firebase credentials secure (not in version control)
☐ Update Firestore security rules (from README.md)
☐ Test with multiple users
☐ Test serial overlap prevention
☐ Test SAAF/74A calculations with sample data
☐ Test Word export functionality
☐ Setup HTTPS for production
☐ Configure CORS for production domain
☐ Setup automated backups
☐ Document user procedures
☐ Train users on system

═══════════════════════════════════════════════════════════════════════════
 SUPPORT RESOURCES
═══════════════════════════════════════════════════════════════════════════

Firebase Help: https://firebase.google.com/docs
Python Help: https://www.python.org/doc/
Flask Help: https://flask.palletsprojects.com/

═══════════════════════════════════════════════════════════════════════════
 YOU'RE ALL SET! 🎉
═══════════════════════════════════════════════════════════════════════════

Your Commission on Audit Cash Examination System is ready to use!

Start creating OR Forms and watch SAAF & 74A auto-populate.

Questions? Check the README.md file for detailed documentation.

═══════════════════════════════════════════════════════════════════════════

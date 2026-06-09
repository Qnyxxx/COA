╔═══════════════════════════════════════════════════════════════════════════╗
║                  SYSTEM TESTING GUIDE & PROCEDURES                       ║
║        Commission on Audit Cash Examination System                        ║
╚═══════════════════════════════════════════════════════════════════════════╝

═══════════════════════════════════════════════════════════════════════════
 UNIT TEST CASES
═══════════════════════════════════════════════════════════════════════════

TEST 1: User Registration & Authentication
──────────────────────────────────────────

Objective: Verify new users can register and login

Steps:
1. Go to http://localhost:8000
2. Click "Register"
3. Fill in:
   - Full Name: "Test User"
   - Email: "testuser@example.com"
   - Password: "password123"
   - Confirm: "password123"
4. Click "Create Account"

Expected Result:
✅ Account created successfully
✅ Redirected to dashboard
✅ User email shown in profile dropdown

Test Data:
- Account: testuser@example.com / password123
- Name: Test User

---

TEST 2: Create OR Form - Valid Data
───────────────────────────────────

Objective: Verify OR Form creation with valid data

Steps:
1. Login with test account
2. Go to "OR Forms" page
3. Fill in:
   - Form Type: "016"
   - Location Type: "Municipality/City"
   - Province: "Ilocos Norte" (auto-filled)
   - Municipality: "Adams"
   - Serial From: "1"
   - Serial To: "50"
   - Amount: "5000.00"
   - Date: (today's date)
4. Click "Save"

Expected Result:
✅ Success message appears
✅ Form appears in Live Ledger
✅ Quantity calculated as 50 (50-1+1)

---

TEST 3: Serial Number Validation
─────────────────────────────────

Objective: Verify serial numbers are validated correctly

Steps:
1. Go to OR Forms page
2. Try to create form with invalid serial:
   - Form Type: "51"
   - Municipality: "Batac"
   - Serial From: "100"
   - Serial To: "50" (To < From)
   - Amount: "1000.00"
3. Try to submit

Expected Result:
❌ Error message: "To must be greater than From"
❌ Form not saved

---

TEST 4: Duplicate Prevention
─────────────────────────────

Objective: Verify overlapping serial ranges are prevented

Steps:
1. Create Form 1:
   - Form Type: "016"
   - Municipality: "Bacarra"
   - Serial: 1-100
   - Amount: 5000.00
   - Save successfully

2. Try to create Form 2:
   - Form Type: "51"
   - Municipality: "Bacarra"
   - Serial: 50-150 (overlaps with 1-100)
   - Amount: 3000.00
   - Try to save

Expected Result:
❌ Error message: "Serial number range overlaps"
❌ Form not saved
✅ Original Form 1 still exists

---

TEST 5: Edit OR Form
───────────────────

Objective: Verify OR Forms can be edited

Steps:
1. Create OR Form (from TEST 2)
2. In Live Ledger, find the form
3. Click "Edit" button
4. Change Amount from "5000.00" to "7500.00"
5. Click "Save Changes"

Expected Result:
✅ Form updated successfully
✅ New amount shown in Live Ledger
✅ SAAF/74A auto-recalculate

---

TEST 6: Delete OR Form
──────────────────────

Objective: Verify OR Forms can be deleted

Steps:
1. Create a test OR Form
2. In Live Ledger, click "Delete" button
3. Confirm deletion

Expected Result:
✅ Form removed from Live Ledger
✅ Confirmation message appears

---

TEST 7: Search and Filter
──────────────────────────

Objective: Verify Live Ledger search works

Steps:
1. Create multiple OR Forms in different municipalities
2. In Live Ledger search box, type "Adams"
3. Observe filtered results

Expected Result:
✅ Only forms from Adams municipality shown
✅ Other municipalities hidden

---

TEST 8: Barangay Input
──────────────────────

Objective: Verify barangay input validation

Steps:
1. Go to OR Forms page
2. Select Location Type: "Barangay"
3. Select Municipality: "Badoc"
4. In Barangay Code field, enter: "32C"
5. Create form

Expected Result:
✅ Form accepted with barangay code "32C"
✅ Municipality shows as "Badoc - 32C" in ledger

Try invalid formats:
- "32" (number only) → ❌ Error
- "ABC1" (letter-number) → ❌ Error
- "32C" (number-letter) → ✅ Accepted
- "ABC" (letters only) → ✅ Accepted

---

TEST 9: SAAF Auto-Calculation
──────────────────────────────

Objective: Verify SAAF data auto-populates

Steps:
1. Create OR Form:
   - Form Type: "016"
   - Serial: 1-50
   - Amount: 5000.00
2. Go to SAAF page
3. Select Year and Location
4. Click "Load Data"

Expected Result:
✅ SAAF table shows entry for Form Type "016"
✅ Quantity shows as 50
✅ Balance of Accountability calculated

---

TEST 10: 74A Auto-Calculation
──────────────────────────────

Objective: Verify 74A data auto-populates

Steps:
1. Create OR Forms with different dates:
   - Form 1: Date = 01/15/2025, Amount = 5000.00
   - Form 2: Date = 02/20/2025, Amount = 3000.00
2. Go to 74A page
3. Select Year: 2025
4. Click "Load Data"

Expected Result:
✅ January row shows 5000.00
✅ February row shows 3000.00
✅ Total shows 8000.00
✅ Amounts in GF column

---

TEST 11: Word Export - SAAF
────────────────────────────

Objective: Verify SAAF export to Word

Steps:
1. Go to SAAF page
2. Load data for a location
3. Click "Export as Word" button
4. Check downloaded file

Expected Result:
✅ File "SAAF_[Location]_[Year].docx" downloads
✅ File opens in Word/LibreOffice
✅ Form structure matches government form
✅ Data populated correctly
✅ Signature lines blank for manual entry

---

TEST 12: Word Export - 74A
────────────────────────────

Objective: Verify 74A export to Word

Steps:
1. Go to 74A page
2. Load data for a location
3. Click "Export as Word" button
4. Check downloaded file

Expected Result:
✅ File "74A_[Location]_[Year].docx" downloads
✅ File opens correctly
✅ Monthly data shown
✅ Total calculated
✅ Currency formatted with ₱ symbol

---

TEST 13: Dark Mode
───────────────────

Objective: Verify dark mode toggle works

Steps:
1. Login to dashboard
2. Click dark mode toggle (moon icon) in top-right
3. Observe page colors change
4. Navigate to different pages
5. Toggle back to light mode

Expected Result:
✅ Dark mode applies to all pages
✅ Text remains readable
✅ Setting persists on page reload

---

TEST 14: Mobile Responsiveness
────────────────────────────────

Objective: Verify system works on mobile devices

Steps:
1. Open browser DevTools (F12)
2. Click device toggle (mobile icon)
3. Select "iPhone 12"
4. Navigate through all pages
5. Try creating/editing OR Forms

Expected Result:
✅ Sidebar collapses/hides
✅ Forms stack vertically
✅ Tables remain readable
✅ Buttons accessible
✅ All functionality works

---

TEST 15: Multiple Users
────────────────────────

Objective: Verify multiple users can use system simultaneously

Steps:
1. Create User 1: user1@example.com
2. Create User 2: user2@example.com
3. User 1 creates OR Form in Adams
4. User 2 creates OR Form in Batac
5. Both view SAAF/74A

Expected Result:
✅ Both users can login
✅ Each sees their forms
✅ SAAF/74A show data from both
✅ No data conflicts
✅ Audit logs track each user

═══════════════════════════════════════════════════════════════════════════
 INTEGRATION TEST CASES
═══════════════════════════════════════════════════════════════════════════

TEST 16: Full Workflow - Monthly Audit
────────────────────────────────────────

Objective: Complete end-to-end monthly audit workflow

Scenario: January 2025 audit for Adams municipality

Steps:
1. User registers and logs in
2. Creates OR Form 016:
   - Serial: 1-50
   - Amount: 10000.00
   - Date: 01/15/2025
3. Creates OR Form 51:
   - Serial: 51-75
   - Amount: 5000.00
   - Date: 01/20/2025
4. Creates OR Form 54:
   - Serial: 76-100
   - Amount: 3000.00
   - Date: 01/25/2025
5. Views SAAF for January
6. Views 74A for January
7. Exports both to Word

Expected Result:
✅ All forms saved
✅ SAAF shows 3 entries
✅ SAAF totals: 75 items, balance calculated
✅ 74A shows January total: 18000.00
✅ Both Word exports complete
✅ Audit trail logs all actions

---

TEST 17: Year-End Reporting
────────────────────────────

Objective: Verify year-end consolidated reporting

Scenario: Complete year 2025 with all months

Steps:
1. Create OR Forms for each month (Jan-Dec)
2. Each month: 3-4 different form types
3. Various municipalities (at least 5)
4. View SAAF for full year
5. View 74A for full year
6. Export both

Expected Result:
✅ All months appear
✅ All municipalities included
✅ SAAF totals correct
✅ 74A yearly total correct
✅ No missing data
✅ Exports include all data

═══════════════════════════════════════════════════════════════════════════
 PERFORMANCE TEST CASES
═══════════════════════════════════════════════════════════════════════════

TEST 18: Large Data Set
──────────────────────

Objective: Verify system handles large amounts of data

Steps:
1. Create 500 OR Forms
   - Vary municipalities
   - Vary form types
   - Vary dates
2. Load SAAF page
3. Load 74A page
4. Try to export

Expected Result:
✅ SAAF loads in < 5 seconds
✅ 74A loads in < 5 seconds
✅ Exports complete in < 10 seconds
✅ No UI freezing
✅ Search still responsive

---

TEST 19: Concurrent Users
─────────────────────────

Objective: Verify system handles multiple concurrent users

Steps:
1. Open system in 5 different browser windows
2. Login as 5 different users
3. Each user creates OR Forms simultaneously
4. Refresh all pages

Expected Result:
✅ All forms saved
✅ No data loss
✅ No conflicts
✅ All users see correct data
✅ Performance acceptable

═══════════════════════════════════════════════════════════════════════════
 SECURITY TEST CASES
═══════════════════════════════════════════════════════════════════════════

TEST 20: Unauthorized Access
─────────────────────────────

Objective: Verify unauthenticated users cannot access system

Steps:
1. Try to access http://localhost:8000/dashboard.html without logging in
2. Try to access http://localhost:8000/or_forms.html directly
3. Try to access API endpoints directly

Expected Result:
❌ Redirected to login page
❌ Cannot access dashboard
❌ API returns 401 Unauthorized

---

TEST 21: Invalid Credentials
─────────────────────────────

Objective: Verify invalid login attempts fail

Steps:
1. Try to login with:
   - Wrong password
   - Non-existent email
   - Empty credentials

Expected Result:
❌ Login fails with error message
❌ Not redirected to dashboard
✅ Correct error messages displayed

═══════════════════════════════════════════════════════════════════════════
 BUG REPORT TEMPLATE
═══════════════════════════════════════════════════════════════════════════

When you find an issue, document it like this:

Title: [Brief description of bug]

Description:
[What happened]

Steps to Reproduce:
1. [Step 1]
2. [Step 2]
3. [Step 3]

Expected Result:
[What should happen]

Actual Result:
[What actually happened]

Environment:
- Browser: [Chrome/Firefox/etc]
- OS: [Windows/Mac/Linux]
- Server: [localhost/production]

Screenshots/Logs:
[Attach any relevant screenshots or error logs]

═══════════════════════════════════════════════════════════════════════════
 FINAL SIGN-OFF CHECKLIST
═══════════════════════════════════════════════════════════════════════════

Before declaring system ready for production:

☐ TEST 1: User Registration - PASSED
☐ TEST 2: Create OR Form - PASSED
☐ TEST 3: Serial Number Validation - PASSED
☐ TEST 4: Duplicate Prevention - PASSED
☐ TEST 5: Edit OR Form - PASSED
☐ TEST 6: Delete OR Form - PASSED
☐ TEST 7: Search and Filter - PASSED
☐ TEST 8: Barangay Input - PASSED
☐ TEST 9: SAAF Auto-Calculation - PASSED
☐ TEST 10: 74A Auto-Calculation - PASSED
☐ TEST 11: Word Export - SAAF - PASSED
☐ TEST 12: Word Export - 74A - PASSED
☐ TEST 13: Dark Mode - PASSED
☐ TEST 14: Mobile Responsiveness - PASSED
☐ TEST 15: Multiple Users - PASSED
☐ TEST 16: Full Workflow - PASSED
☐ TEST 17: Year-End Reporting - PASSED
☐ TEST 18: Large Data Set - PASSED
☐ TEST 19: Concurrent Users - PASSED
☐ TEST 20: Unauthorized Access - PASSED
☐ TEST 21: Invalid Credentials - PASSED

☐ No critical bugs found
☐ Performance acceptable
☐ Security verified
☐ Documentation complete
☐ User training completed
☐ Backup procedures in place

═══════════════════════════════════════════════════════════════════════════
 TEST RESULTS SUMMARY
═══════════════════════════════════════════════════════════════════════════

Total Tests: 21
Passed: ___
Failed: ___
Not Applicable: ___

Tester Name: ________________
Date: ________________
Signature: ________________

APPROVED FOR PRODUCTION: ☐ YES ☐ NO

═══════════════════════════════════════════════════════════════════════════

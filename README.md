# Python Email Sending POC

This Proof of Concept demonstrates sending an email using Python, Yagmail, and a Gmail App Password.  
It verifies that email sending can be automated for notifications, reports, or system alerts.

---

## 🚀 Setup Instructions

### 1. Install dependencies

Create a virtual environment (optional) and install required packages:

pip install -r requirements.txt

---

### 2. Create a `.env` file with the following:

SENDER_EMAIL=your_gmail_here
SENDER_PASSWORD=your_app_password_here
RECEIVER_EMAIL=receiver_email_here

⚠️ Important:  
You must use a Gmail App Password, not your regular Gmail password.

---

### 3. Run the POC

python send_email.py

---

### 4. Expected Output

Email sent successfully!

---

## 📌 Notes (Technical Details)

- Gmail SMTP only works when 2-Step Verification (2FA) is enabled.
- After enabling 2FA, the user must generate an App Password from:
  https://myaccount.google.com/apppasswords
- Regular Gmail passwords WILL NOT work with SMTP for Python.
- Yagmail is a Python wrapper for smtplib, simplifying email sending.
- This POC is suitable for:
  - Notifications
  - System Alerts
  - Testing Email Automation
- SMTP Details used in this POC:
  - Host: smtp.gmail.com
  - Port: 587
  - Security: STARTTLS (handled internally by yagmail)
- Do NOT commit your `.env` file to Git (it contains credentials).
- Personal Gmail accounts work fine.
- Corporate Outlook accounts (like Nagarro Outlook) block SMTP unless:
  - IT/security explicitly enables SMTP AUTH
  - Azure admin grants app permissions
  - App Password or OAuth is configured

Conclusion:  
This POC works reliably using Gmail + App Password.  
Corporate emails generally cannot be used without security approval.

---

## ✅ Result

This POC confirms successful email sending using:

Python + Gmail SMTP + Yagmail + App Password
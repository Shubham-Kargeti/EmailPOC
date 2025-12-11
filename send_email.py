"""
Features:
- Console + RotatingFile logging (no secrets printed)
- Exponential backoff retry logic (configurable via env)
- Catches common exceptions and logs stack traces
- Returns clear status and exit code for automated checks
"""

import os
import sys
import time
import socket
import logging
import traceback
from logging.handlers import RotatingFileHandler

from dotenv import load_dotenv
import yagmail
import smtplib
import ssl

# Load environment variables
load_dotenv()

SENDER = os.getenv("SENDER_EMAIL")
PASSWORD = os.getenv("SENDER_PASSWORD")
RECEIVER = os.getenv("RECEIVER_EMAIL")

# Optional configs (with sensible defaults)
LOG_FILE = os.getenv("LOG_FILE", "email_poc.log")
LOG_MAX_BYTES = int(os.getenv("LOG_MAX_BYTES", 5 * 1024 * 1024))  # 5 MB
LOG_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT", 3))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 4))
BASE_BACKOFF = float(os.getenv("BASE_BACKOFF_SECONDS", 2.0))  # seconds

# Validate essential env vars
if not (SENDER and PASSWORD and RECEIVER):
    print("Missing environment variables. Ensure SENDER_EMAIL, SENDER_PASSWORD, RECEIVER_EMAIL are set in .env")
    sys.exit(2)

# --- Logging setup ---
logger = logging.getLogger("email_poc")
logger.setLevel(logging.DEBUG)

# Console handler (INFO level)
ch = logging.StreamHandler()
ch.setLevel(logging.INFO)
ch_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
ch.setFormatter(ch_formatter)
logger.addHandler(ch)

# Rotating file handler (DEBUG level)
fh = RotatingFileHandler(LOG_FILE, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUP_COUNT)
fh.setLevel(logging.DEBUG)
fh_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")
fh.setFormatter(fh_formatter)
logger.addHandler(fh)

def mask_email(email: str) -> str:
    """Return a masked version of an email for safe logging."""
    try:
        local, domain = email.split("@", 1)
        if len(local) <= 2:
            masked_local = local[0] + "*"
        else:
            masked_local = local[0] + "*" * (len(local) - 2) + local[-1]
        return f"{masked_local}@{domain}"
    except Exception:
        return "****"

def send_mail():
    """Send an email using yagmail with retries and backoff."""
    masked_sender = mask_email(SENDER)
    masked_receiver = mask_email(RECEIVER)

    logger.info("Starting email POC")
    logger.debug("Sender: %s, Receiver: %s, Max retries: %d", masked_sender, masked_receiver, MAX_RETRIES)

    attempt = 0
    last_exception = None

    while attempt < MAX_RETRIES:
        attempt += 1
        try:
            logger.info("Attempt %d/%d: connecting to SMTP via yagmail", attempt, MAX_RETRIES)
            # yagmail will handle STARTTLS by default for smtp.gmail.com / port 587
            yag = yagmail.SMTP(user=SENDER, password=PASSWORD)
            subject = "POC Email using Python"
            contents = "Hello — this is a test email sent using Python + Yagmail (POC)."

            logger.debug("Sending email: subject='%s'", subject)
            yag.send(to=RECEIVER, subject=subject, contents=contents)
            logger.info("Email sent successfully to %s (attempt %d)", masked_receiver, attempt)
            return 0  # success exit code

        except smtplib.SMTPAuthenticationError as e:
            # Authentication errors should not be retried endlessly
            logger.error("SMTP authentication failed: %s", e)
            logger.debug(traceback.format_exc())
            last_exception = e
            break  # don't retry auth errors

        except (ssl.SSLError, smtplib.SMTPException, socket.timeout, socket.error) as e:
            # Network/SSL related issues — candidate for retry
            logger.warning("Attempt %d failed with network/SMTP error: %s", attempt, e)
            logger.debug(traceback.format_exc())
            last_exception = e

        except Exception as e:
            # Catch-all for other exceptions from yagmail or unexpected issues
            logger.error("Attempt %d failed with unexpected error: %s", attempt, e)
            logger.debug(traceback.format_exc())
            last_exception = e

        # If we will retry, compute backoff
        if attempt < MAX_RETRIES:
            sleep_time = BASE_BACKOFF * (2 ** (attempt - 1))
            logger.info("Retrying after %.1f seconds (attempt %d/%d)...", sleep_time, attempt + 1, MAX_RETRIES)
            time.sleep(sleep_time)
        else:
            logger.error("Exceeded max retries (%d). Giving up.", MAX_RETRIES)

    # Final failure handling
    logger.error("Email sending failed. Last error: %s", repr(last_exception))
    logger.debug("Full last exception traceback:\n%s", "".join(traceback.format_exception(None, last_exception, last_exception.__traceback__)) if last_exception else "No exception captured.")
    return 1  # failure exit code

if __name__ == "__main__":
    exit_code = send_mail()
    # Friendly console message for quick verification
    if exit_code == 0:
        print("Email sent successfully!")
    else:
        print("Failed to send email. Check logs in", LOG_FILE)
    sys.exit(exit_code)



#Simple Code Without logging and error handling:
# import os
# from dotenv import load_dotenv
# import yagmail

# # Load environment variables
# load_dotenv()

# SENDER = os.getenv("SENDER_EMAIL")
# PASSWORD = os.getenv("SENDER_PASSWORD")
# RECEIVER = os.getenv("RECEIVER_EMAIL")

# if not all([SENDER, PASSWORD, RECEIVER]):
#     raise SystemExit("Error: Missing environment variables in .env")

# def main():
#     try:
#         yag = yagmail.SMTP(SENDER, PASSWORD)

#         yag.send(
#             to=RECEIVER,
#             subject="POC Email using Python",
#             contents="Hello, this is a test email sent using Python + Yagmail."
#         )

#         print("Email sent successfully!")

#     except Exception as e:
#         print("Failed to send email:", e)

# if __name__ == "__main__":
#     main()


# send_email.py
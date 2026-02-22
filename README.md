# WhatsApp Bot Setup Instructions

## 1. Clone the Repository

```
git clone <repo-url>
cd whatsapp-bot
```

## 2. Create and Activate a Virtual Environment

```
python3 -m venv venv
source venv/bin/activate
```

## 3. Install Dependencies

```
pip install flask twilio apscheduler python-dotenv
```

## 4. Set Up Environment Variables

- Copy your .env file into this directory, or create a new one with:

```
PORT=5002
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
TWILIO_CONTENT_SID=HXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

## 5. Start the Server

```
python app.py
```

## 6. Expose Your Server with ngrok

```
ngrok http 5002
```

- Copy the HTTPS forwarding URL from ngrok output.

## 7. Configure Twilio Sandbox Webhook

- In Twilio Console, set the webhook URL to:

```
https://<ngrok-id>.ngrok-free.dev/whatsapp/inbound
```

## 8. Join the Sandbox from WhatsApp

- Send `join <code>` to the Twilio sandbox number from your WhatsApp.

## 9. Test Your Bot

- Send commands like `REMINDME 1`, `STOP`, or `START` to your sandbox WhatsApp number.

---

If you move the project, always recreate the virtual environment and reinstall dependencies as above.

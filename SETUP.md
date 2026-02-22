# WhatsApp Chatbot Setup Instructions

## 1. Ngrok Setup

- Download and install ngrok from https://ngrok.com/
- Run your Flask app: `python app.py`
- In a new terminal, run: `ngrok http 5000`
- Copy the HTTPS forwarding URL from ngrok output.

## 2. Twilio Setup

- Sign up at https://www.twilio.com/
- Activate the WhatsApp Sandbox and get your sandbox number.
- Set your webhook URL in Twilio Console to your ngrok HTTPS URL + `/whatsapp` (e.g., `https://xxxx.ngrok.io/whatsapp`).
- Set environment variables for your Twilio credentials:
  - `TWILIO_ACCOUNT_SID`
  - `TWILIO_AUTH_TOKEN`
  - `TWILIO_WHATSAPP_NUMBER` (e.g., `whatsapp:+14155238886`)

## 3. User Opt-In

- Users must send a message to your WhatsApp number to opt-in.

## 4. Sending Notifications

- Use the `send_notification(to, message)` function in `app.py` to send WhatsApp messages.

## 5. Deployment

- Deploy your Flask app to a cloud service (Heroku, AWS, etc.) for production use.

---

For more details, see Twilio's WhatsApp documentation: https://www.twilio.com/docs/whatsapp

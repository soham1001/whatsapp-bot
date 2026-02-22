
import os
import time
import json
from flask import Flask, request, Response
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
from db import (
	init_db, upsert_user, is_opted_in, queue_notification,
	fetch_due_notifications, mark_notification_sent, mark_notification_failed
)

load_dotenv()
init_db()

TWILIO_ACCOUNT_SID = os.environ['TWILIO_ACCOUNT_SID']
TWILIO_AUTH_TOKEN = os.environ['TWILIO_AUTH_TOKEN']
TWILIO_WHATSAPP_FROM = os.environ['TWILIO_WHATSAPP_FROM']
TWILIO_CONTENT_SID = os.environ.get('TWILIO_CONTENT_SID')

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
app = Flask(__name__)

@app.route("/whatsapp/inbound", methods=['POST'])
def whatsapp_inbound():
	from_ = request.form.get('From')
	body = (request.form.get('Body') or '').strip()
	upsert_user(from_, last_inbound_at=int(time.time() * 1000))
	resp = MessagingResponse()

	if body.lower() == 'stop':
		upsert_user(from_, opted_in=0)
		resp.message("✅ You are unsubscribed. Reply START to enable notifications again.")
		return Response(str(resp), mimetype="text/xml")
	if body.lower() == 'start':
		upsert_user(from_, opted_in=1)
		resp.message("✅ Notifications enabled.")
		return Response(str(resp), mimetype="text/xml")
	if not is_opted_in(from_):
		resp.message("You are currently unsubscribed. Reply START to enable notifications.")
		return Response(str(resp), mimetype="text/xml")

	if body.lower().startswith('remindme '):
		try:
			minutes = int(body.split()[1])
			scheduled_at = int(time.time() * 1000) + minutes * 60 * 1000
			queue_notification(
				wa_to=from_,
				type_='session',
				body=f"⏰ Reminder: this is your reminder after {minutes} minutes.",
				content_sid=None,
				content_variables=None,
				scheduled_at=scheduled_at
			)
			resp.message(f"Scheduled! I will remind you in {minutes} minutes.")
			return Response(str(resp), mimetype="text/xml")
		except Exception:
			pass

	resp.message("Hi! Commands:\n• REMINDME <minutes>\n• STOP / START")
	return Response(str(resp), mimetype="text/xml")

def send_session_message(to, body):
	client.messages.create(
		from_=TWILIO_WHATSAPP_FROM,
		to=to,
		body=body
	)

def send_template_message(to, content_sid, content_variables):
	client.messages.create(
		to=to,
		content_sid=content_sid,
		content_variables=json.dumps(content_variables),
		from_=TWILIO_WHATSAPP_FROM
	)

def notification_scheduler():
	now = int(time.time() * 1000)
	for n in fetch_due_notifications(now):
		id_, wa_to, type_, body, content_sid, content_variables, scheduled_at, status, error = n
		try:
			if type_ == 'session':
				send_session_message(wa_to, body)
			elif type_ == 'template':
				send_template_message(
					wa_to,
					content_sid or TWILIO_CONTENT_SID,
					json.loads(content_variables) if content_variables else {}
				)
			mark_notification_sent(id_)
		except Exception as e:
			mark_notification_failed(id_, str(e))

scheduler = BackgroundScheduler()
scheduler.add_job(notification_scheduler, 'interval', minutes=1)
scheduler.start()

if __name__ == "__main__":
	app.run(port=int(os.environ.get("PORT", 5002)))

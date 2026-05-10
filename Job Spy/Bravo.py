import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = "smtp-relay.brevo.com"
SMTP_PORT = 465  # SSL/TLS
SMTP_USER = os.getenv("BREVO_SMTP_USER")
SMTP_PASS = os.getenv("BREVO_SMTP_KEY")

msg = EmailMessage()
msg["From"] = "[sarthak.k33333@gmail.com]"
msg["To"] = "[sarthak.k1412@gmail.com]"
msg["Subject"] = "Hello via SSL"
msg.set_content("Sent over port 465 (SSL/TLS).")

with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=30) as s:
    s.login(SMTP_USER, SMTP_PASS)
    s.send_message(msg)


# import os
# import smtplib
# from email.message import EmailMessage

# SMTP_SERVER = "smtp-relay.brevo.com"
# SMTP_PORT = 587  # STARTTLS
# SMTP_USER = "965f76001@smtp-brevo.com"  # your SMTP login email
# SMTP_PASS = os.getenv("BREVO_SMTP_KEY")

# FROM = "sarthak.k33333@gmail.com"     # must exist in Brevo as a validated sender
# TO = "sarthak.k1412@gmail.com"

# msg = EmailMessage()
# msg["From"] = FROM
# msg["To"] = TO
# msg["Subject"] = "Hello from Brevo SMTP"
# msg.set_content("This message was sent via Brevo SMTP with Python.")

# with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as s:
#     s.set_debuglevel(1) 
#     s.ehlo()
#     s.starttls()
#     s.ehlo()
#     s.login(SMTP_USER, SMTP_PASS)
#     s.send_message(msg)


# Create a campaign\
# ------------------
# Include the Brevo library\
# from __future__ import print_function
# import time
# import sib_api_v3_sdk
# from sib_api_v3_sdk.rest import ApiException
# from pprint import pprint

# # Instantiate the client\
# sib_api_v3_sdk.configuration.api_key['api-key'] = 'YOUR_API_V3_KEY'
# api_instance = sib_api_v3_sdk.EmailCampaignsApi()
# # Define the campaign settings\
# email_campaigns = sib_api_v3_sdk.CreateEmailCampaign(
#                 name= "Campaign sent via the API",
#                 subject= "My subject",
#                 sender= {"name": "From name", "email": "myfromemail@mycompany.com"},
#                 type= "classic",
#                 # Content that will be sent\
#                 html_content= "Congratulations! You successfully sent this example campaign via the Brevo API.",
#                 # Select the recipients\
#                 recipients= {"listIds": [2, 7]},
#                 # Schedule the sending in one hour\
#                 scheduled_at= "2018-01-01 00:00:01"
#         )   
# # Make the call to the client\
# try:
#     api_response = api_instance.create_email_campaign(email_campaigns)
#     print(api_response)
# except ApiException as e:
#     print("Exception when calling EmailCampaignsApi->create_email_campaign: %s\n" % e)
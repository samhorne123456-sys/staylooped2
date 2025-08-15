import os, requests
def send_email(to_email:str, subject:str, html:str)->bool:
    key=os.getenv("SENDGRID_API_KEY",""); sender=os.getenv("EMAIL_FROM","no-reply@example.com")
    if not key: print("[Email LOG]", to_email, subject); return True
    try:
        r=requests.post("https://api.sendgrid.com/v3/mail/send",
            headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"},
            json={"personalizations":[{"to":[{"email":to_email}]}],"from":{"email":sender},"subject":subject,"content":[{"type":"text/html","value":html}]},
            timeout=15)
        return r.status_code in (200,202)
    except Exception: return False

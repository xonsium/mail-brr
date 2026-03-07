import os
import smtplib
import qrcode
from io import BytesIO
from flask import Flask, render_template, request, jsonify, flash
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = '98a7sd8a78sd97a'

ENV_PATH = ".env"


def send_email(to_email, subject, body, is_html, buffer=None):
    """Send an email using SMTP"""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg['From'] = os.environ.get('MAIL_DEFAULT_SENDER')
        msg['To'] = to_email
        
        if buffer:
            image = MIMEImage(buffer.read())
            image.add_header('Content-ID', '<qr_code>')
            msg.attach(image)
            
        if is_html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP(os.environ.get('MAIL_SERVER'),
                         587) as server:
            server.starttls()
            server.login(os.environ.get('MAIL_USERNAME'),
                        os.environ.get('MAIL_PASSWORD'))
            server.send_message(msg)
            
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


@app.route("/")
def index():
    return render_template("index.html")


@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        # 1. Get raw text
        new_content = request.form.get("env_data")
        
        # 2. Fix the "Extra Newline" bug by removing \r characters
        # and stripping whitespace from the very beginning/end
        cleaned_content = new_content.replace('\r\n', '\n').replace('\r', '\n').strip()

        try:
            # 3. Use newline='' to prevent Python from adding extra \r on Windows
            with open(ENV_PATH, "w", encoding="utf-8", newline='\n') as f:
                f.write(cleaned_content)
            flash("Settings saved successfully!", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")

    # Read logic remains the same...
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            current_env_text = f.read()
    else:
        current_env_text = ""

    return render_template('settings.html', env_text=current_env_text)



@app.route("/send-bulk", methods=["POST"])
def send_bulk():
    data = request.json
    subject = data['subject']
    qr_field = data['qrCode']
    html_temp = data['html']
    rows = data["rows"]
    buffer = None
    total = len(rows)
    sent = 0

    try:
        for row in rows:
            recipient = row.get("email")
            if not recipient:
                print(f'Error: No Recepient (no column named email) {recipient}')
            
            if qr_field:
                qr = qrcode.make(row.get("code"))
                buffer = BytesIO()
                qr.save(buffer, format="PNG")
                buffer.seek(0)

            personalized_html = html_temp
            for key, value in row.items():
                placeholder = "{{" + key + "}}"
                personalized_html = personalized_html.replace(placeholder, str(value))
                
            succ = send_email(recipient, subject, personalized_html, is_html=True, buffer=buffer)
            if succ:
                sent += 1
            else:
                print(f'Error: Could not send email to recepient {recipient}')
                continue
            
            print(f"[+] Update -- Sent: {sent} & Total: {total}")
            
        return jsonify({'message':'sent all emails'})
    except Exception as e:
        print('e')
        return jsonify({'message': f"error: {str(e)}"})

if __name__ == "__main__":
    app.run(debug=True)
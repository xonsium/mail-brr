import os
import smtplib
import qrcode
from io import BytesIO
from pathlib import Path
from flask import Flask, render_template, request, jsonify, flash
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.application import MIMEApplication
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = '98a7sd8a78sd97a'

ENV_PATH = ".env"
ATTACHMENT_DIR = Path(os.environ.get('ATTACHMENT_DIR', 'attachments'))


def send_email(to_email, subject, body, is_html, buffer=None, attachments=None, attachment_dir=ATTACHMENT_DIR):
    """Send an email using SMTP"""
    try:
        msg = MIMEMultipart("mixed")
        msg["Subject"] = subject
        msg['From'] = os.environ.get('MAIL_DEFAULT_SENDER')
        msg['To'] = to_email

        body_part = MIMEMultipart("alternative")
        if is_html:
            body_part.attach(MIMEText(body, 'html'))
        else:
            body_part.attach(MIMEText(body, 'plain'))

        if buffer:
            image = MIMEImage(buffer.read())
            image.add_header('Content-ID', '<qr_code>')
            related_part = MIMEMultipart('related')
            related_part.attach(body_part)
            related_part.attach(image)
            msg.attach(related_part)
        else:
            msg.attach(body_part)

        if attachments:
            for filename in attachments:
                if not filename:
                    continue
                file_path = Path(filename)
                if not file_path.is_absolute():
                    file_path = attachment_dir / file_path.name

                if not file_path.exists():
                    raise FileNotFoundError(f"Attachment not found: {file_path}")

                with open(file_path, 'rb') as f:
                    part = MIMEApplication(f.read(), _subtype='pdf')
                    part.add_header('Content-Disposition', 'attachment', filename=file_path.name)
                    msg.attach(part)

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
    qr_field = data.get('qrCode')
    html_temp = data['html']
    rows = data["rows"]
    total = len(rows)
    sent = 0

    try:
        for row in rows:
            recipient = row.get("email")
            if not recipient:
                print(f'Error: No recipient (no column named email) in row {row}')
                continue

            if qr_field:
                qr_value = row.get(qr_field)
                if qr_value is not None:
                    qr = qrcode.make(qr_value)
                    buffer = BytesIO()
                    qr.save(buffer, format="PNG")
                    buffer.seek(0)
                else:
                    buffer = None
            else:
                buffer = None

            personalized_html = html_temp
            for key, value in row.items():
                placeholder = "{{" + key + "}}"
                personalized_html = personalized_html.replace(placeholder, str(value))

            attachment_filename = row.get("attachment") or row.get("attachment_filename")
            attachments = [attachment_filename] if attachment_filename else None

            succ = send_email(
                recipient,
                subject,
                personalized_html,
                is_html=True,
                buffer=buffer,
                attachments=attachments
            )
            if succ:
                sent += 1
            else:
                print(f'Error: Could not send email to recipient {recipient}')
                continue

            print(f"[+] Update -- Sent: {sent} & Total: {total}")

        return jsonify({'message':'sent all emails'})
    except Exception as e:
        print(e)
        return jsonify({'message': f"error: {str(e)}"})

if __name__ == "__main__":
    app.run(debug=True)
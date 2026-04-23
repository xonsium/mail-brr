Here’s a clean, complete `README.md` you can drop into your GitHub repo:

---

# 📧 Flask Mail Automation Tool

A lightweight mail automation tool built with **Python + Flask** that lets you send personalized emails using Excel data, dynamic templates, QR codes, and images.

---

## ✨ Features

* 📊 Import recipient data from Excel files
* 📨 Dynamic email templates using placeholders like `{full_name}`
* ⚠️ Strict column naming:

  * Must be **single word**
  * Must be **lowercase**
  * Example: `email`, `full_name`, `institution`
* 🖼️ Embed images directly from the web interface
* 🔳 Generate and insert QR codes via UI button
* ⚡ Simple Flask-based web interface
* 🔐 Environment-based email configuration

---

## 🧠 Template Syntax

Use placeholders directly matching your Excel column names:

```
Hello {full_name},

Welcome to our event!
```

✅ Correct:

```
{full_name}
```

❌ Incorrect:

```
{ full_name }
```

---

## 📁 Project Structure

```
.
├── app.py
├── templates/
├── static/
├── uploads/
├── .env
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/mail-automation-tool.git
cd mail-automation-tool
```

---

### 2. Create a virtual environment

```bash
python -m venv venv
```

---

### 3. Activate the virtual environment

#### On Windows:

```bash
venv\Scripts\activate
```

#### On macOS/Linux:

```bash
source venv/bin/activate
```

---

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 5. Configure environment variables

Create a `.env` file in the root directory:

```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
MAIL_DEFAULT_SENDER=your_email@gmail.com
```

⚠️ **Important:**
If using Gmail, you must use an **App Password**, not your regular password.

---

## ▶️ Running the Application

```bash
python app.py
```

The app will run on:

```
http://127.0.0.1:5000
```

---

## 📤 Using the Tool

1. Upload your Excel file (`.xlsx`)
2. Ensure column names follow rules:

   * lowercase
   * single word
3. Write your email template using `{column_name}`
4. Optionally:

   * Add QR codes using the UI button
   * Insert images
5. Send emails 🚀

---

## 📌 Example Excel Format

| email                                 | full_name | institution |
| ------------------------------------- | --------- | ----------- |
| [test@mail.com](mailto:test@mail.com) | John Doe  | ABC College |

---
# 💰 FinTrack AI – Smart Expense Tracker & Budget Planner

🚀 **Live Demo:** https://fintrack-ai-udnd.onrender.com/

---

## 📌 Overview

FinTrack AI is an intelligent personal finance web application that helps users track expenses, manage budgets, and gain useful financial insights.

It simplifies money management using automation and a clean, user-friendly interface.

---

## ✨ Features

- 🤖 AI-powered Expense Tracking  
- 📊 Interactive Dashboard & Analytics  
- 💸 Income vs Expense Insights  
- 📅 Budget Planning  
- 📂 Categorized Transactions  
- 📈 Financial Reports  
- 🔐 User Authentication  

---

## 🛠️ Tech Stack

### 💻 Frontend
- HTML
- CSS
- JavaScript

### ⚙️ Backend
- Python (Flask/Django)

### 🗄️ Database
- SQLite / PostgreSQL / MongoDB

### ☁️ Deployment
- Render

---

## ☁️ Deployment Instructions (Render)

This application is built as a monolithic Flask app, meaning both the frontend (HTML/CSS/JS) and backend (Python/Flask) are hosted together. You do not need a separate frontend server.

The project is already configured for deployment on [Render](https://render.com/) via the included `render.yaml` file.

**Steps to deploy:**
1. Create a Render account if you don't have one.
2. Go to the Render Dashboard and click **New** -> **Blueprint**.
3. Connect your GitHub repository containing this code.
4. Render will automatically read the `render.yaml` file, provision the Web Service, install dependencies, and start the app using `gunicorn wsgi:app`.
5. Your app will be live at the generated `.onrender.com` URL.

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/fintrack-ai.git
cd fintrack-ai
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

### 4. Open in Browser
```
http://localhost:5000
```

---

## 📂 Project Structure

```
fintrack-ai/
│── static/          # CSS, JS, Images
│── templates/       # HTML files
│── app.py           # Backend logic
│── requirements.txt
│── database.db
```

---

## 🎯 Future Improvements

- 🔔 Smart alerts for overspending  
- 📱 Mobile optimization  
- 🧠 Advanced AI recommendations  
- 📊 Export reports (PDF/CSV)  
- 🌍 Multi-currency support  

---

## 🤝 Contributing

1. Fork the repository  
2. Create your branch (`git checkout -b feature-name`)  
3. Commit changes (`git commit -m "Added feature"`)  
4. Push (`git push origin feature-name`)  
5. Open a Pull Request  

---

## 👨‍💻 Author

Nayan Kumbhare  
Aspiring AI&&DS Student | AI & Web Dev Enthusiast  

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!

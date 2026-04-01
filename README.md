# URL Shortener with Analytics
A production-ready URL shortener built with **FastAPI**, **MySQL**, **Redis**, **Celery**, and **React**.  
It allows you to create short links, track detailed analytics, and includes advanced features like custom slugs, password protection, QR codes, and AB testing.

## Features

### Implemented in v1
- Short link creation with custom slugs
- Analytics dashboard (clicks over time, top countries, referrers, devices)
- Redis caching for instant redirects
- Async click recording with Celery
- Expiration and max clicks limits
- QR code generation
- API key authentication with rate limiting

### Planned for v2
- Password‑protected links 
- AB testing with weighted distribution
- Webhook on click (POST to external URL)
- Link‑in‑bio page builder
- UTM parameter injection

---
## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: MySQL 8+
- **Cache & Message Broker**: Redis
- **Async Worker**: Celery
- **Frontend**: React, Chart.js, Axios
- **Deployment**: Any platform supporting Python/Node (Render, Railway, etc.)
---

## Prerequisites
- Python 3.10 or higher and pip
- Node.js 16 or higher and npm
- MySQL 8.0 or later running on localhost:3306
- Redis running on localhost:6379
- A terminal (Command Prompt on Windows, or any Unix shell)

---
## Run & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/arihercodes/url-shortener.git
cd url-shortener
```

### 2. Set Up the Backend
#### 2.1 Create a Virtual Environment
```bash
cd backend
python -m venv venv
# Activate it:
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate
```
#### 2.2 Install Python Dependencies
```bash
pip install -r requirements.txt
```
#### 2.3 Configure Environment Variables
Create a .env file inside the backend folder by copying the example:
```bash
DATABASE_URL=mysql+pymysql://root:your_mysql_password@localhost:3306/urlshortener
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
BASE_URL=http://localhost:8000
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

#### 2.4 Create the Database
Log into MySQL and run:
```sql
CREATE DATABASE urlshortener;
```

#### 2.5 Create Tables
The tables are created automatically when you run the FastAPI server for the first time.
You can start it now (and stop it after a moment) or wait until step 2.7. If you skip this and go straight to 2.6, the scripts will fail – run the server once first.

#### 2.6 Create a User and an API Key
Run the helper scripts:
```bash
python create_user.py
python create_api_key.py
```
The second script prints a long string – this is your API key.
Copy it – you’ll need it for the frontend.

#### 2.7 Start the Backend Services
You need two terminals inside the backend folder (both with the virtual environment activated).

Terminal 1 – FastAPI server:
```bash
uvicorn app.main:app --reload
Terminal 2 – Celery worker (use --pool=solo on Windows):
```

```bash
celery -A app.tasks.celery_app worker --loglevel=info --pool=solo
```

### 3. Set Up the Frontend
#### 3.1 Install Dependencies
Open a new terminal, go to the frontend folder:
```bash
cd frontend
npm install
```

#### 3.2 Configure the API URL (optional)
If your backend runs on a different port, set the environment variable:
```bash
# On Windows (Command Prompt)
set REACT_APP_API_URL=http://localhost:8000
```

#### 3.3 Start the Frontend Development Server
```bash
npm start
```
The dashboard will open at http://localhost:3000.

#### 3.4 Provide Your API Key
Open the browser console (F12) and run:
```javascript
localStorage.setItem('api_key', 'your-api-key-here');
```
Replace your-api-key-here with the key you obtained in step 2.6.
Refresh the page – you are now logged in.

## How to Use
### Create a Short Link
1. On the dashboard, fill in the form:
- Original URL (e.g., https://www.example.com)
- Custom slug (optional, e.g., my-link)
- Expiration, max clicks, password (all optional)
2. Click Create Short Link.
3. The link appears in the list below. Click the short URL to test the redirect.

### View Analytics
1. Click the Analytics button next to any link.
2. A modal will show a total clicks count and four interactive charts:
- Clicks Over Time – line chart
- Top Countries – pie chart
- Top Referrers – bar chart
- Devices – pie chart
3. Click any chart to open a larger, zoomed‑in view.

## Main Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | `/links` | Create a new short link. Requires `X-API-Key` header. |
| GET    | `/links` | List all links for the authenticated user. |
| GET    | `/{short_code}` | Redirect to the original URL (no authentication required). |
| GET    | `/analytics/{link_id}` | Get analytics data for a specific link. |
| GET    | `/qr/{short_code}` | Generate QR code for a short link. |

## License
MIT


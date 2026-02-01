# 🚀 DataSpark - Full Stack Setup Guide

Complete guide to run the entire DataSpark platform (Backend + Frontend)

---

## 📋 Prerequisites

### Required
- **Python 3.11+** (for backend)
- **Node.js 18+** (for frontend)
- **pip** (Python package manager)
- **npm** or **yarn** (Node package manager)

### Optional
- **Docker** (for containerized deployment)
- **PostgreSQL** (for production database)
- **Redis** (for future Celery integration)

---

## 🎯 Quick Start (5 Minutes)

### Step 1: Clone Repository
```bash
git clone <your-repo-url>
cd dataspark
```

### Step 2: Start Backend
```bash
# Terminal 1
cd backend
pip install -r requirements.txt
cp .env.example .env
python -m app.main
```

Backend running at: **http://localhost:8000**  
API Docs at: **http://localhost:8000/docs**

### Step 3: Start Frontend
```bash
# Terminal 2 (new terminal)
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Frontend running at: **http://localhost:3000**

### Step 4: Test It!
1. Open http://localhost:3000
2. Click "Get Started"
3. Create an account
4. Login and explore!

---

## 📁 Project Overview

```
dataspark/
├── backend/          # FastAPI + Python
│   ├── app/         # Application code
│   ├── uploads/     # File storage
│   └── dataspark.db # SQLite database
│
├── frontend/         # Next.js + TypeScript
│   ├── app/         # Pages and layouts
│   ├── lib/         # API client
│   └── store/       # State management
│
└── docs/            # Documentation
    ├── README.md
    ├── QUICKSTART.md
    ├── PROGRESS.md
    └── ...
```

---

## 🔧 Detailed Setup

### Backend Setup

#### 1. Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### 2. Configure Environment
```bash
cp .env.example .env
```

Edit `.env`:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./dataspark.db
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

#### 3. Initialize Database
```bash
# Database tables are created automatically on first run
python -m app.main
```

#### 4. Verify Backend
```bash
# Test health endpoint
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","database":"connected",...}
```

### Frontend Setup

#### 1. Install Node Dependencies
```bash
cd frontend
npm install
```

#### 2. Configure Environment
```bash
cp .env.local.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### 3. Start Development Server
```bash
npm run dev
```

#### 4. Verify Frontend
Open browser: http://localhost:3000

---

## 🧪 Testing the Full Stack

### 1. Create Account
```bash
# Via Frontend
1. Go to http://localhost:3000
2. Click "Get Started"
3. Fill registration form
4. Submit

# Via API (curl)
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "test123"
  }'
```

### 2. Login
```bash
# Via Frontend
1. Go to http://localhost:3000/login
2. Enter credentials
3. Click "Sign In"

# Via API (curl)
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username_or_email": "testuser",
    "password": "test123"
  }'
```

### 3. Access Dashboard
```bash
# Via Frontend
1. After login, you're redirected to /dashboard
2. See welcome message
3. Explore quick actions

# Via API (curl)
# Get your token from login response, then:
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🐳 Docker Setup (Alternative)

### Option 1: Backend Only
```bash
cd backend
docker-compose up -d
```

Services:
- API: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### Option 2: Full Stack (Coming Soon)
```bash
# Root docker-compose.yml (to be created)
docker-compose up -d
```

---

## 🔐 Authentication Flow

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │
       │ 1. POST /auth/register
       ▼
┌─────────────┐
│  Frontend   │
│  (Next.js)  │
└──────┬──────┘
       │
       │ 2. POST /auth/login
       ▼
┌─────────────┐
│   Backend   │
│  (FastAPI)  │
└──────┬──────┘
       │
       │ 3. Returns JWT tokens
       ▼
┌─────────────┐
│ localStorage│
│  - access   │
│  - refresh  │
└──────┬──────┘
       │
       │ 4. All requests include token
       ▼
┌─────────────┐
│  Protected  │
│  Endpoints  │
└─────────────┘
```

---

## 📊 API Endpoints

### Authentication
- `POST /auth/register` - Create account
- `POST /auth/login` - Get JWT tokens
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user
- `POST /auth/logout` - Logout

### CSV Processing
- `POST /csv/analyze` - Upload and analyze CSV
- `POST /csv/process` - Apply preprocessing

### Image Processing
- `POST /images/analyze` - Analyze image dataset
- `POST /images/process` - Process images
- `GET /images/jobs/{id}/status` - Check status
- `GET /images/jobs/{id}/download` - Download results

### Analytics
- `GET /api/history` - Upload history
- `GET /api/analytics` - Usage statistics

### Health
- `GET /health` - API health check

**Full API Docs**: http://localhost:8000/docs

---

## 🎨 Frontend Pages

### Public Pages
- `/` - Landing page
- `/login` - Login page
- `/register` - Registration page

### Protected Pages (Require Login)
- `/dashboard` - Main dashboard
- `/dashboard/csv` - CSV processing (coming soon)
- `/dashboard/images` - Image processing (coming soon)
- `/dashboard/history` - Upload history (coming soon)

---

## 🔧 Development Workflow

### Backend Development
```bash
# Terminal 1
cd backend
python -m app.main

# Auto-reload on file changes (if using uvicorn directly)
uvicorn app.main:app --reload
```

### Frontend Development
```bash
# Terminal 2
cd frontend
npm run dev

# Auto-reload on file changes (built-in)
```

### Making Changes

#### Backend Changes
1. Edit files in `backend/app/`
2. Server auto-reloads (if using --reload)
3. Test at http://localhost:8000/docs

#### Frontend Changes
1. Edit files in `frontend/app/`
2. Browser auto-refreshes
3. See changes at http://localhost:3000

---

## 🐛 Troubleshooting

### Backend Issues

#### Port 8000 Already in Use
```bash
# Find process
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Kill process or use different port
PORT=8001 python -m app.main
```

#### Database Errors
```bash
# Delete and recreate database
rm dataspark.db
python -m app.main  # Auto-creates tables
```

#### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Frontend Issues

#### Port 3000 Already in Use
```bash
# Use different port
PORT=3001 npm run dev
```

#### Cannot Connect to API
1. Check backend is running: http://localhost:8000/health
2. Verify `NEXT_PUBLIC_API_URL` in `.env.local`
3. Check CORS settings in backend

#### Build Errors
```bash
# Clear cache
rm -rf .next node_modules
npm install
npm run dev
```

### CORS Issues

If frontend can't connect to backend:

1. **Check backend CORS settings** (`backend/app/core/config.py`):
```python
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

2. **Restart backend** after changes

---

## 🚀 Production Deployment

### Backend (Railway)
```bash
# 1. Push to GitHub
git add .
git commit -m "Deploy backend"
git push

# 2. Deploy to Railway
- Go to railway.app
- New Project → Deploy from GitHub
- Select repository
- Set root directory: backend
- Add environment variables
- Deploy!
```

### Frontend (Vercel)
```bash
# 1. Push to GitHub (if not done)
git push

# 2. Deploy to Vercel
- Go to vercel.com
- New Project → Import from GitHub
- Select repository
- Set root directory: frontend
- Add environment variable:
  NEXT_PUBLIC_API_URL=https://your-backend-url.railway.app
- Deploy!
```

---

## 📈 Performance Tips

### Backend
- Use PostgreSQL in production (not SQLite)
- Enable Redis caching
- Add Celery for background jobs
- Use gunicorn with multiple workers

### Frontend
- Enable Next.js image optimization
- Use dynamic imports for large components
- Implement code splitting
- Add service worker for offline support

---

## 🎯 Next Steps

### Immediate
1. ✅ Backend running
2. ✅ Frontend running
3. ✅ Can create account
4. ✅ Can login
5. ✅ Can access dashboard

### Short Term
1. 🔄 Build CSV upload page
2. 🔄 Build image upload page
3. 🔄 Add history page
4. 🔄 Deploy to production

### Long Term
1. 📋 Add analytics dashboard
2. 📋 Add user profile
3. 📋 Add team features
4. 📋 Add API webhooks

---

## 📚 Additional Resources

### Documentation
- **Backend**: `backend/README.md`
- **Frontend**: `frontend/README.md`
- **Quick Start**: `QUICKSTART.md`
- **Progress**: `PROGRESS.md`
- **Architecture**: `ARCHITECTURE.md`

### External Links
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Railway Docs](https://docs.railway.app/)
- [Vercel Docs](https://vercel.com/docs)

---

## 🎉 Success!

If you can:
- ✅ Access http://localhost:8000/docs
- ✅ Access http://localhost:3000
- ✅ Create an account
- ✅ Login successfully
- ✅ See the dashboard

**Congratulations! Your full-stack DataSpark platform is running!** 🚀

---

## 💡 Pro Tips

1. **Keep both terminals open** - One for backend, one for frontend
2. **Use the API docs** - http://localhost:8000/docs for testing
3. **Check browser console** - For frontend errors
4. **Check terminal logs** - For backend errors
5. **Use React DevTools** - For debugging frontend state

---

## 🆘 Getting Help

1. **Check documentation** - Most answers are in the docs
2. **Check logs** - Terminal output shows errors
3. **Test API directly** - Use /docs endpoint
4. **Clear cache** - Sometimes fixes weird issues
5. **Restart servers** - Turn it off and on again!

---

**Happy coding! Build something amazing!** ✨

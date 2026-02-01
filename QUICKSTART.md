# 🚀 DataSpark - Quick Start Guide

Get DataSpark running in 5 minutes!

---

## Option 1: Local Development (Fastest)

### Prerequisites
- Python 3.11+
- pip

### Steps

1. **Navigate to backend**
```bash
cd backend
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Create environment file**
```bash
# Copy the example
cp .env.example .env

# Or create manually with minimum config:
echo "SECRET_KEY=dev-secret-key-change-in-production" > .env
echo "DATABASE_URL=sqlite:///./dataspark.db" >> .env
```

4. **Run the application**
```bash
python -m app.main
```

5. **Access the API**
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

---

## Option 2: Docker (Production-like)

### Prerequisites
- Docker
- Docker Compose

### Steps

1. **Navigate to backend**
```bash
cd backend
```

2. **Start all services**
```bash
docker-compose up -d
```

This starts:
- DataSpark API (port 8000)
- PostgreSQL database (port 5432)
- Redis (port 6379)

3. **Access the API**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

4. **View logs**
```bash
docker-compose logs -f api
```

5. **Stop services**
```bash
docker-compose down
```

---

## 🧪 Testing the API

### 1. Check Health
```bash
curl http://localhost:8000/health
```

### 2. Register a User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### 3. Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username_or_email": "testuser",
    "password": "testpass123"
  }'
```

Save the `access_token` from the response!

### 4. Upload and Analyze CSV
```bash
# Replace YOUR_TOKEN with the access_token from login
curl -X POST http://localhost:8000/csv/analyze \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@your_dataset.csv"
```

### 5. View Interactive Docs
Open http://localhost:8000/docs in your browser for a full interactive API explorer!

---

## 📊 Sample API Workflow

### Complete CSV Processing Flow

1. **Register** → Get user account
2. **Login** → Get JWT token
3. **Upload CSV** → Get analysis with quality score
4. **Review recommendations** → See AI-powered suggestions
5. **Apply actions** → Process the dataset
6. **Download** → Get cleaned CSV

### Example Response (CSV Analysis)
```json
{
  "filename": "sales_data.csv",
  "row_count": 1000,
  "column_count": 8,
  "quality_metrics": {
    "overall_score": 75,
    "has_duplicates": true,
    "duplicate_count": 15,
    "missing_data_percentage": 12.5,
    "recommendations": [
      "Duplicates detected - consider removal",
      "Moderate missing data - imputation recommended"
    ]
  },
  "column_analysis": [
    {
      "column_name": "price",
      "data_type": "float64",
      "missing_values": 50,
      "missing_percentage": 5.0,
      "recommended_action": "impute_median",
      "confidence_score": 85,
      "suggestions": ["impute_mean", "impute_median", "impute_knn"]
    }
  ]
}
```

---

## 🎯 Next Steps

### For Development
1. Explore the API docs at `/docs`
2. Try different CSV files
3. Test image processing with ZIP files
4. Check analytics at `/api/analytics`

### For Production
1. Update `SECRET_KEY` in `.env`
2. Switch to PostgreSQL
3. Configure cloud storage
4. Deploy to Railway/Heroku
5. Build the frontend (Phase 5)

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in app/main.py or use:
python -m app.main --port 8001
```

### Database Errors
```bash
# Delete and recreate database
rm dataspark.db
python -m app.main  # Will auto-create tables
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Docker Issues
```bash
# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

---

## 📚 Documentation

- **Full README**: `backend/README.md`
- **Progress Tracker**: `PROGRESS.md`
- **API Docs**: http://localhost:8000/docs (when running)
- **Architecture**: See `PROGRESS.md` for detailed structure

---

## 💡 Tips

1. **Use the interactive docs** at `/docs` - it's the easiest way to test
2. **Save your JWT token** - you'll need it for authenticated requests
3. **Start with small CSV files** - test with <1000 rows first
4. **Check logs** - helpful for debugging issues
5. **Use Postman/Insomnia** - for more complex API testing

---

## 🎉 You're Ready!

DataSpark is now running. Start uploading datasets and see the AI-powered analysis in action!

**Need help?** Check the full documentation or create an issue on GitHub.

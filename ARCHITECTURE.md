# 🏗️ DataSpark Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         DataSpark Platform                       │
│                                                                   │
│  ┌──────────────┐         ┌──────────────┐                      │
│  │   Frontend   │────────▶│   Backend    │                      │
│  │  (Phase 5)   │  HTTP   │   FastAPI    │                      │
│  │  Next.js     │  REST   │     API      │                      │
│  └──────────────┘         └──────┬───────┘                      │
│                                   │                               │
│                          ┌────────┴────────┐                     │
│                          │                 │                     │
│                    ┌─────▼─────┐    ┌─────▼─────┐              │
│                    │ Database  │    │   Redis   │              │
│                    │ SQLite/   │    │  (Phase 4)│              │
│                    │PostgreSQL │    │   Cache   │              │
│                    └───────────┘    └───────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Backend Architecture (Current)

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI Application                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                     API Layer (Routers)                   │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  /auth/*     │  /csv/*      │  /images/*   │  /api/*     │  │
│  │  Register    │  Analyze     │  Analyze     │  History    │  │
│  │  Login       │  Process     │  Process     │  Analytics  │  │
│  │  Refresh     │              │  Status      │             │  │
│  │  Logout      │              │  Download    │             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                            │                                     │
│  ┌──────────────────────────▼──────────────────────────────┐  │
│  │                   Services Layer                         │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  AuthService  │  CSVService   │  ImageService           │  │
│  │  - JWT tokens │  - Analysis   │  - Analysis             │  │
│  │  - Password   │  - Quality    │  - Processing           │  │
│  │  - Users      │  - Processing │  - Quality check        │  │
│  └──────────────────────────▲──────────────────────────────┘  │
│                            │                                     │
│  ┌──────────────────────────┴──────────────────────────────┐  │
│  │                    Models Layer                          │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  User         │  FileUpload   │  DataProcessingJob      │  │
│  │  UserSession  │  AnalysisResult│ ImageDatasetJob        │  │
│  │  Preferences  │  ColumnAnalysis│ UsageAnalytics         │  │
│  └──────────────────────────▲──────────────────────────────┘  │
│                            │                                     │
│  ┌──────────────────────────┴──────────────────────────────┐  │
│  │                   Core Layer                             │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │  Config       │  Security     │  Database   │  Logging  │  │
│  │  - Settings   │  - JWT        │  - Engine   │  - Setup  │  │
│  │  - Env vars   │  - Passwords  │  - Sessions │  - Format │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Request Flow

### 1. CSV Analysis Flow

```
User
  │
  │ 1. POST /csv/analyze (with CSV file)
  ▼
┌─────────────────┐
│  API Router     │  2. Validate JWT token
│  (csv.py)       │  3. Check file type
└────────┬────────┘
         │
         │ 4. Call service
         ▼
┌─────────────────┐
│  CSVService     │  5. Save file to disk
│                 │  6. Parse CSV with pandas
│                 │  7. Calculate quality score
│                 │  8. Analyze each column
│                 │  9. Generate recommendations
└────────┬────────┘
         │
         │ 10. Save to database
         ▼
┌─────────────────┐
│  Database       │  11. Store FileUpload
│                 │  12. Store AnalysisResult
└────────┬────────┘
         │
         │ 13. Return response
         ▼
User receives:
  - Quality score (0-100)
  - Column analysis
  - Recommendations
  - Confidence scores
```

### 2. Authentication Flow

```
User
  │
  │ 1. POST /auth/login
  ▼
┌─────────────────┐
│  API Router     │  2. Validate credentials
│  (auth.py)      │
└────────┬────────┘
         │
         │ 3. Call service
         ▼
┌─────────────────┐
│  AuthService    │  4. Find user in DB
│                 │  5. Verify password (bcrypt)
│                 │  6. Generate JWT tokens
│                 │     - Access token (30 min)
│                 │     - Refresh token (7 days)
└────────┬────────┘
         │
         │ 7. Return tokens
         ▼
User receives:
  - access_token
  - refresh_token
  - user info

User
  │
  │ 8. Subsequent requests with:
  │    Authorization: Bearer <access_token>
  ▼
All protected endpoints
```

### 3. Image Processing Flow

```
User
  │
  │ 1. POST /images/analyze (with ZIP file)
  ▼
┌─────────────────┐
│  API Router     │  2. Validate JWT token
│  (image.py)     │  3. Check file type (.zip)
└────────┬────────┘
         │
         │ 4. Call service
         ▼
┌─────────────────┐
│  ImageService   │  5. Save ZIP to disk
│                 │  6. Extract and analyze images
│                 │  7. Detect corrupted images
│                 │  8. Analyze formats/dimensions
│                 │  9. Generate quality warnings
└────────┬────────┘
         │
         │ 10. Save to database
         ▼
┌─────────────────┐
│  Database       │  11. Store ImageDatasetJob
│                 │  12. Store analysis results
└────────┬────────┘
         │
         │ 13. Return job_id
         ▼
User receives:
  - job_id
  - image_count
  - formats detected
  - quality warnings

User
  │
  │ 14. POST /images/process (with actions)
  ▼
Background processing starts
  │
  │ 15. User polls: GET /images/jobs/{id}/status
  ▼
Status updates:
  - queued → running → completed

User
  │
  │ 16. GET /images/jobs/{id}/download
  ▼
Download processed ZIP
```

---

## Database Schema

```
┌──────────────┐         ┌──────────────┐
│    users     │────────▶│user_sessions │
│              │         │              │
│ id           │         │ session_token│
│ username     │         │ refresh_token│
│ email        │         │ expires_at   │
│ password_hash│         └──────────────┘
│ role         │
└──────┬───────┘
       │
       │ 1:N
       │
       ▼
┌──────────────┐         ┌──────────────┐
│file_uploads  │────────▶│analysis_     │
│              │         │  results     │
│ id           │         │              │
│ filename     │         │ quality_score│
│ storage_path │         │ analysis_data│
│ quality_score│         └──────┬───────┘
│ has_duplicates│               │
└──────┬───────┘               │ 1:N
       │                        │
       │ 1:N                    ▼
       │                 ┌──────────────┐
       ▼                 │column_       │
┌──────────────┐         │  analyses    │
│data_         │         │              │
│ processing_  │         │ column_name  │
│   jobs       │         │ confidence   │
│              │         │ recommended  │
│ status       │         └──────────────┘
│ actions      │
│ progress     │
└──────────────┘

┌──────────────┐
│image_dataset_│
│    jobs      │
│              │
│ status       │
│ actions      │
│ corrupted    │
│ output_path  │
└──────────────┘
```

---

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Security Layers                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Layer 1: CORS Middleware                                    │
│  ├─ Allowed origins configuration                            │
│  ├─ Credentials support                                      │
│  └─ Method/header restrictions                               │
│                                                               │
│  Layer 2: JWT Authentication                                 │
│  ├─ Token generation (HS256)                                 │
│  ├─ Token validation                                         │
│  ├─ Expiry checking                                          │
│  └─ Refresh token rotation                                   │
│                                                               │
│  Layer 3: Password Security                                  │
│  ├─ bcrypt hashing                                           │
│  ├─ Salt generation                                          │
│  └─ Secure comparison                                        │
│                                                               │
│  Layer 4: Input Validation                                   │
│  ├─ Pydantic schemas                                         │
│  ├─ File type checking                                       │
│  ├─ Size limits                                              │
│  └─ SQL injection prevention (ORM)                           │
│                                                               │
│  Layer 5: Rate Limiting (Phase 4)                            │
│  ├─ Per-user limits                                          │
│  ├─ Per-endpoint limits                                      │
│  └─ IP-based throttling                                      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### CSV Processing Pipeline

```
Raw CSV File
     │
     ▼
┌─────────────┐
│   Parse     │  pandas.read_csv()
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Analyze    │  For each column:
│             │  - Data type
│             │  - Missing values
│             │  - Unique values
│             │  - Statistics
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Quality     │  Calculate:
│ Scoring     │  - Missing data %
│             │  - Duplicate count
│             │  - Class imbalance
│             │  - Type consistency
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Generate    │  For each column:
│ Recommend-  │  - Suggested actions
│ ations      │  - Confidence scores
│             │  - Reasoning
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Return     │  JSON response with:
│  Analysis   │  - Quality score
│             │  - Column analysis
│             │  - Recommendations
└─────────────┘
```

### Image Processing Pipeline

```
ZIP Archive
     │
     ▼
┌─────────────┐
│  Extract    │  zipfile.ZipFile()
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Analyze    │  For each image:
│             │  - Format
│             │  - Dimensions
│             │  - Color mode
│             │  - Corruption check
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Process    │  Apply actions:
│             │  - Resize
│             │  - Enhance
│             │  - Filter
│             │  - Transform
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Package    │  Create new ZIP
│             │  with processed images
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Return     │  Download link
│  Result     │
└─────────────┘
```

---

## Deployment Architecture

### Development (Current)

```
┌─────────────────────────────────────┐
│         Local Machine                │
│                                      │
│  ┌────────────────────────────────┐ │
│  │  FastAPI (port 8000)           │ │
│  │  - SQLite database             │ │
│  │  - File storage (local disk)   │ │
│  └────────────────────────────────┘ │
│                                      │
└─────────────────────────────────────┘
```

### Production (Phase 6)

```
┌─────────────────────────────────────────────────────────┐
│                    Cloud Platform                        │
│                   (Railway/Heroku)                       │
│                                                           │
│  ┌──────────────┐      ┌──────────────┐                │
│  │   Frontend   │      │   Backend    │                │
│  │   (Vercel)   │─────▶│  (Railway)   │                │
│  │   Next.js    │ HTTPS │   FastAPI    │                │
│  └──────────────┘      └──────┬───────┘                │
│                               │                          │
│                    ┌──────────┴──────────┐              │
│                    │                     │              │
│              ┌─────▼─────┐        ┌─────▼─────┐        │
│              │PostgreSQL │        │   Redis   │        │
│              │ (Railway) │        │ (Railway) │        │
│              └───────────┘        └───────────┘        │
│                                                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Cloud Storage (S3/Cloudinary)            │  │
│  │         - CSV files                              │  │
│  │         - Image datasets                         │  │
│  └──────────────────────────────────────────────────┘  │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

---

## Technology Stack Details

### Backend
```
FastAPI 0.104+
├── Pydantic 2.0+ (validation)
├── SQLAlchemy 2.0+ (ORM)
├── python-jose (JWT)
├── passlib (password hashing)
├── pandas 2.1+ (data processing)
├── scikit-learn 1.3+ (ML preprocessing)
├── Pillow 10.1+ (image processing)
└── uvicorn (ASGI server)
```

### Database
```
Development: SQLite
Production: PostgreSQL 15+
├── Connection pooling
├── Migrations (Alembic - Phase 4)
└── Backup strategy
```

### Deployment
```
Docker
├── Multi-stage builds
├── Layer caching
└── Health checks

Cloud Platforms
├── Railway (backend + DB)
├── Vercel (frontend)
└── Cloudinary (file storage)
```

---

## Performance Considerations

### Current Optimizations
- ✅ Database connection pooling
- ✅ File deduplication (SHA256 hashing)
- ✅ Efficient pandas operations
- ✅ Background task processing
- ✅ Proper indexing on database

### Future Optimizations (Phase 4)
- 🔄 Celery for distributed processing
- 🔄 Redis caching
- 🔄 CDN for static files
- 🔄 Database query optimization
- 🔄 Horizontal scaling

---

## Scalability Path

```
Current (Single Instance)
     │
     ▼
Phase 4 (Background Jobs)
     │
     ▼
Phase 6 (Cloud Deployment)
     │
     ▼
Future (Distributed System)

┌─────────────────────────────────────┐
│      Load Balancer                   │
└──────────┬──────────────────────────┘
           │
    ┌──────┴──────┐
    │             │
┌───▼───┐    ┌───▼───┐
│ API 1 │    │ API 2 │
└───┬───┘    └───┬───┘
    │             │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │  Database   │
    │  (Primary)  │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │  Database   │
    │  (Replica)  │
    └─────────────┘
```

---

This architecture is designed to be:
- **Scalable**: Easy to add more instances
- **Maintainable**: Clean separation of concerns
- **Secure**: Multiple security layers
- **Performant**: Optimized data flow
- **Deployable**: Docker and cloud-ready

**Current Status**: Production-ready for small to medium scale
**Next Steps**: Add Celery (Phase 4) or Frontend (Phase 5)

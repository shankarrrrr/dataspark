# ✅ Deployment Checklist

Quick checklist to deploy DataSpark to production.

---

## 📋 Pre-Deployment

### Code Preparation
- [ ] All code committed to Git
- [ ] Code pushed to GitHub
- [ ] `.env` files not committed (in `.gitignore`)
- [ ] Dependencies up to date
- [ ] No hardcoded secrets

### Testing
- [ ] Backend runs locally
- [ ] Frontend runs locally
- [ ] Can create account
- [ ] Can login
- [ ] Dashboard loads

---

## 🚀 Backend Deployment (Railway)

### Setup
- [ ] Railway account created
- [ ] GitHub connected to Railway
- [ ] New project created
- [ ] Repository imported

### Configuration
- [ ] Root directory set to `backend`
- [ ] PostgreSQL database added
- [ ] Environment variables configured:
  - [ ] `SECRET_KEY` (generate new one!)
  - [ ] `DATABASE_URL` (from PostgreSQL)
  - [ ] `ENVIRONMENT=production`
  - [ ] `DEBUG=false`
  - [ ] `ALLOWED_ORIGINS` (will update after frontend)

### Deployment
- [ ] Build successful
- [ ] Deployment successful
- [ ] Domain generated
- [ ] Backend URL copied

### Verification
- [ ] Health endpoint works: `/health`
- [ ] API docs accessible: `/docs`
- [ ] Can register user via API
- [ ] Can login via API

**Backend URL**: `https://________________.railway.app`

---

## 🎨 Frontend Deployment (Vercel)

### Setup
- [ ] Vercel account created
- [ ] GitHub connected to Vercel
- [ ] New project created
- [ ] Repository imported

### Configuration
- [ ] Root directory set to `frontend`
- [ ] Framework detected as Next.js
- [ ] Environment variable added:
  - [ ] `NEXT_PUBLIC_API_URL` (your Railway URL)

### Deployment
- [ ] Build successful
- [ ] Deployment successful
- [ ] Domain assigned
- [ ] Frontend URL copied

### Verification
- [ ] Landing page loads
- [ ] Can navigate to login
- [ ] Can navigate to register
- [ ] Styling looks correct

**Frontend URL**: `https://________________.vercel.app`

---

## 🔗 Connect Frontend & Backend

### Update Backend CORS
- [ ] Go to Railway backend service
- [ ] Update `ALLOWED_ORIGINS` with Vercel URL
- [ ] Redeploy backend

### Test End-to-End
- [ ] Visit frontend URL
- [ ] Click "Get Started"
- [ ] Fill registration form
- [ ] Submit (should work!)
- [ ] Login with new account
- [ ] Access dashboard
- [ ] See welcome message

---

## 🔒 Security Check

### Backend
- [ ] `SECRET_KEY` is random and secure (not default)
- [ ] `DEBUG=false` in production
- [ ] CORS only allows your frontend domain
- [ ] Using PostgreSQL (not SQLite)
- [ ] HTTPS enabled (automatic on Railway)

### Frontend
- [ ] `NEXT_PUBLIC_API_URL` uses HTTPS
- [ ] No secrets in client code
- [ ] Environment variables set correctly
- [ ] HTTPS enabled (automatic on Vercel)

---

## 📊 Post-Deployment

### Monitoring
- [ ] Railway logs accessible
- [ ] Vercel logs accessible
- [ ] No errors in logs
- [ ] Database connected

### Documentation
- [ ] Update README with live URLs
- [ ] Add deployment date
- [ ] Document any issues encountered

### Sharing
- [ ] Add to portfolio
- [ ] Share on LinkedIn
- [ ] Add to resume
- [ ] Share with friends

---

## 🎯 URLs to Save

```
Backend API:     https://________________.railway.app
API Docs:        https://________________.railway.app/docs
Frontend:        https://________________.vercel.app
GitHub Repo:     https://github.com/________/dataspark
```

---

## 🐛 Common Issues

### Backend won't start
- Check logs in Railway
- Verify all environment variables set
- Check Python version in `runtime.txt`

### Frontend can't connect to backend
- Verify `NEXT_PUBLIC_API_URL` is correct
- Check CORS settings in backend
- Test backend URL directly

### Database connection fails
- Verify PostgreSQL service is running
- Check `DATABASE_URL` is set correctly
- View Railway logs for specific error

---

## ✅ Success Criteria

You're successfully deployed when:

- [x] Backend health endpoint returns `{"status":"healthy"}`
- [x] Frontend landing page loads
- [x] Can create new account
- [x] Can login successfully
- [x] Dashboard loads after login
- [x] No CORS errors in browser console
- [x] No errors in Railway logs
- [x] No errors in Vercel logs

---

## 🎉 Deployment Complete!

Once all checkboxes are checked, your DataSpark platform is **LIVE**! 🚀

**Next steps**:
1. Test all features thoroughly
2. Monitor logs for any issues
3. Share your live URL
4. Continue building features

---

**Deployment Date**: _______________

**Deployed By**: _______________

**Status**: 🟢 Live | 🟡 Issues | 🔴 Down

---

## 📞 Quick Links

- **Railway Dashboard**: https://railway.app/dashboard
- **Vercel Dashboard**: https://vercel.com/dashboard
- **Deployment Guide**: See `DEPLOYMENT_GUIDE.md`
- **Troubleshooting**: See `DEPLOYMENT_GUIDE.md` → Troubleshooting section

---

**Good luck with your deployment!** 🌟

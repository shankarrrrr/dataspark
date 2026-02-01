# DataSpark Frontend

Modern Next.js frontend for the DataSpark AI Preprocessing Platform.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ 
- npm or yarn

### Installation

1. **Install dependencies**
```bash
npm install
# or
yarn install
```

2. **Create environment file**
```bash
cp .env.local.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. **Run development server**
```bash
npm run dev
# or
yarn dev
```

4. **Open browser**
Visit [http://localhost:3000](http://localhost:3000)

## 📁 Project Structure

```
frontend/
├── app/                    # Next.js 14 App Router
│   ├── page.tsx           # Landing page
│   ├── login/             # Login page
│   ├── register/          # Registration page
│   ├── dashboard/         # Dashboard (protected)
│   └── layout.tsx         # Root layout
├── components/            # Reusable components
├── lib/                   # Utilities
│   └── api.ts            # Axios API client
├── store/                 # State management
│   └── authStore.ts      # Authentication store (Zustand)
├── public/                # Static assets
└── styles/                # Global styles
```

## 🎨 Features

### Implemented
- ✅ Landing page with features
- ✅ User authentication (login/register)
- ✅ Protected dashboard
- ✅ JWT token management
- ✅ Automatic token refresh
- ✅ Toast notifications
- ✅ Responsive design
- ✅ Dark mode ready

### Coming Soon
- 🔄 CSV upload and analysis
- 🔄 Image dataset processing
- 🔄 Job status monitoring
- 🔄 Upload history
- 🔄 Analytics dashboard
- 🔄 User profile settings

## 🛠️ Technology Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **HTTP Client**: Axios
- **Icons**: Lucide React
- **Notifications**: React Hot Toast

## 📝 Available Scripts

```bash
# Development
npm run dev          # Start dev server (port 3000)

# Production
npm run build        # Build for production
npm run start        # Start production server

# Linting
npm run lint         # Run ESLint
```

## 🔐 Authentication Flow

1. User registers/logs in
2. Backend returns JWT tokens (access + refresh)
3. Tokens stored in localStorage
4. Access token sent with each API request
5. Automatic refresh on 401 errors
6. Logout clears tokens

## 🎯 Environment Variables

```env
# Required
NEXT_PUBLIC_API_URL=http://localhost:8000

# Optional
NEXT_PUBLIC_APP_NAME=DataSpark
NEXT_PUBLIC_APP_VERSION=1.0.0
```

## 🚀 Deployment

### Vercel (Recommended)

1. **Push to GitHub**
```bash
git add .
git commit -m "Add frontend"
git push
```

2. **Deploy to Vercel**
- Go to [vercel.com](https://vercel.com)
- Import your repository
- Set environment variables
- Deploy!

### Manual Deployment

```bash
# Build
npm run build

# Start
npm run start
```

## 🎨 Customization

### Colors
Edit `tailwind.config.ts`:
```typescript
theme: {
  extend: {
    colors: {
      primary: {
        // Your colors
      },
    },
  },
}
```

### API URL
Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=https://your-api-url.com
```

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Use different port
PORT=3001 npm run dev
```

### API Connection Issues
- Check backend is running on port 8000
- Verify NEXT_PUBLIC_API_URL in .env.local
- Check CORS settings in backend

### Build Errors
```bash
# Clear cache and rebuild
rm -rf .next
npm run build
```

## 📚 Learn More

- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Zustand](https://github.com/pmndrs/zustand)
- [React Hot Toast](https://react-hot-toast.com/)

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Submit pull request

---

**Built with ❤️ using Next.js 14 and Tailwind CSS**

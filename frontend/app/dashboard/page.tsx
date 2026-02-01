'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useAuthStore } from '@/store/authStore'
import { Sparkles, Database, Image, TrendingUp, LogOut, Upload, History } from 'lucide-react'

export default function DashboardPage() {
  const router = useRouter()
  const { user, isAuthenticated, logout, fetchUser } = useAuthStore()

  useEffect(() => {
    fetchUser()
  }, [fetchUser])

  useEffect(() => {
    if (!isAuthenticated && user === null) {
      router.push('/login')
    }
  }, [isAuthenticated, user, router])

  const handleLogout = () => {
    logout()
    router.push('/')
  }

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <Sparkles className="h-8 w-8 text-blue-600" />
              <span className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                DataSpark
              </span>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-gray-700">
                Welcome, <span className="font-semibold">{user.first_name || user.username}</span>
              </span>
              <button
                onClick={handleLogout}
                className="flex items-center space-x-2 text-gray-700 hover:text-red-600 transition"
              >
                <LogOut className="h-5 w-5" />
                <span>Logout</span>
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl p-8 text-white mb-8">
          <h1 className="text-3xl font-bold mb-2">
            Welcome back, {user.first_name || user.username}! 👋
          </h1>
          <p className="text-blue-100">
            Ready to preprocess some data? Choose an option below to get started.
          </p>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <Link
            href="/dashboard/csv"
            className="bg-white p-6 rounded-xl shadow-sm hover:shadow-lg transition border-2 border-transparent hover:border-blue-500"
          >
            <Database className="h-12 w-12 text-blue-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Process CSV</h3>
            <p className="text-gray-600">
              Upload and analyze CSV files with AI-powered recommendations
            </p>
          </Link>

          <Link
            href="/dashboard/images"
            className="bg-white p-6 rounded-xl shadow-sm hover:shadow-lg transition border-2 border-transparent hover:border-purple-500"
          >
            <Image className="h-12 w-12 text-purple-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Process Images</h3>
            <p className="text-gray-600">
              Batch process image datasets with quality detection
            </p>
          </Link>

          <Link
            href="/dashboard/history"
            className="bg-white p-6 rounded-xl shadow-sm hover:shadow-lg transition border-2 border-transparent hover:border-green-500"
          >
            <History className="h-12 w-12 text-green-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">View History</h3>
            <p className="text-gray-600">
              Access your previous uploads and processing jobs
            </p>
          </Link>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white p-6 rounded-xl shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">Total Uploads</p>
                <p className="text-3xl font-bold text-gray-900">0</p>
              </div>
              <Upload className="h-12 w-12 text-blue-600 opacity-20" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">Processing Jobs</p>
                <p className="text-3xl font-bold text-gray-900">0</p>
              </div>
              <TrendingUp className="h-12 w-12 text-purple-600 opacity-20" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">Success Rate</p>
                <p className="text-3xl font-bold text-gray-900">100%</p>
              </div>
              <Sparkles className="h-12 w-12 text-green-600 opacity-20" />
            </div>
          </div>
        </div>

        {/* Getting Started */}
        <div className="mt-8 bg-white p-6 rounded-xl shadow-sm">
          <h2 className="text-2xl font-bold mb-4">Getting Started</h2>
          <div className="space-y-4">
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-semibold">
                1
              </div>
              <div>
                <h3 className="font-semibold">Upload Your Data</h3>
                <p className="text-gray-600">
                  Choose CSV or image dataset and upload your files
                </p>
              </div>
            </div>
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-semibold">
                2
              </div>
              <div>
                <h3 className="font-semibold">Review AI Analysis</h3>
                <p className="text-gray-600">
                  Get quality scores and smart recommendations
                </p>
              </div>
            </div>
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-semibold">
                3
              </div>
              <div>
                <h3 className="font-semibold">Apply Preprocessing</h3>
                <p className="text-gray-600">
                  Select actions and download cleaned data
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
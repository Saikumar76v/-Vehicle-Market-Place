import { Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { loadStripe } from '@stripe/stripe-js'
import { Elements } from '@stripe/react-stripe-js'
import { Layout } from './components/Layout'
import { ProtectedRoute } from './components/ProtectedRoute'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/auth/LoginPage'
import { RegisterPage } from './pages/auth/RegisterPage'
import { SearchPage } from './pages/vehicles/SearchPage'
import { VehicleDetailsPage } from './pages/vehicles/VehicleDetailsPage'
import CreateListingPage from './pages/vehicles/CreateListingPage'
import EditListingPage from './pages/vehicles/EditListingPage'
import DashboardPage from './pages/dashboard/DashboardPage'
import ListingsPage from './pages/dashboard/ListingsPage'
import OffersPage from './pages/dashboard/OffersPage'
import TransactionsPage from './pages/dashboard/TransactionsPage'
import CheckoutPage from './pages/CheckoutPage'
import TransactionSuccessPage from './pages/TransactionSuccessPage'
import AdminDashboard from './pages/admin/AdminDashboard'

// Initialize Stripe
const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLISHABLE_KEY || '')

// Initialize React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      retry: 1,
    },
  },
})

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Elements stripe={stripePromise}>
        <Layout>
          <Routes>
            {/* Public routes */}
            <Route path="/" element={<HomePage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/vehicles" element={<SearchPage />} />
            <Route path="/vehicles/:id" element={<VehicleDetailsPage />} />

            {/* Protected routes - Dashboard (any authenticated user) */}
            <Route path="/dashboard" element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            } />
            <Route path="/dashboard/listings" element={
              <ProtectedRoute>
                <ListingsPage />
              </ProtectedRoute>
            } />
            <Route path="/dashboard/offers" element={
              <ProtectedRoute>
                <OffersPage />
              </ProtectedRoute>
            } />
            <Route path="/dashboard/transactions" element={
              <ProtectedRoute>
                <TransactionsPage />
              </ProtectedRoute>
            } />

            {/* Protected routes - Seller/Admin only */}
            <Route path="/dashboard/vehicles/create" element={
              <ProtectedRoute roles={['seller', 'admin']}>
                <CreateListingPage />
              </ProtectedRoute>
            } />
            <Route path="/dashboard/vehicles/:id/edit" element={
              <ProtectedRoute roles={['seller', 'admin']}>
                <EditListingPage />
              </ProtectedRoute>
            } />

            {/* Transaction routes (authenticated users only) */}
            <Route path="/checkout/:offerId" element={
              <ProtectedRoute>
                <CheckoutPage />
              </ProtectedRoute>
            } />
            <Route path="/transaction/:transactionId/success" element={
              <ProtectedRoute>
                <TransactionSuccessPage />
              </ProtectedRoute>
            } />

            {/* Admin routes */}
            <Route path="/admin" element={
              <ProtectedRoute roles={['admin']}>
                <AdminDashboard />
              </ProtectedRoute>
            } />

            {/* Fallback route */}
            <Route path="*" element={<div className="text-center mt-8">Page Not Found</div>} />
          </Routes>
        </Layout>
      </Elements>
    </QueryClientProvider>
  )
}

export default App

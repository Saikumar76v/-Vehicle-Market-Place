export interface User {
  id: number
  email: string
  first_name: string
  last_name: string
  phone?: string
  location?: string
  role: 'buyer' | 'seller' | 'admin'
  is_active: boolean
  is_verified: boolean
  avatar_url?: string
  rating: number
  total_ratings: number
  created_at: string
  updated_at?: string
}

export interface Vehicle {
  id: number
  owner_id: number
  make: string
  model: string
  year: number
  vehicle_type: 'car' | 'truck' | 'suv' | 'van' | 'motorcycle' | 'other'
  condition: 'excellent' | 'good' | 'fair' | 'poor'
  price: string
  negotiable: boolean
  mileage?: number
  fuel_type?: string
  transmission?: string
  body_type?: string
  color?: string
  vin?: string
  registration_number?: string
  location: string
  city?: string
  state?: string
  zip_code?: string
  title: string
  description?: string
  main_image?: string
  status: 'active' | 'pending' | 'sold' | 'inactive'
  is_available: boolean
  is_featured: boolean
  views_count: number
  created_at: string
  updated_at?: string
  owner: User
  images: VehicleImage[]
}

export interface VehicleImage {
  id: number
  vehicle_id: number
  image_url: string
  is_main: boolean
  order: number
  created_at: string
}

export interface Offer {
  id: number
  vehicle_id: number
  buyer_id: number
  seller_id: number
  amount: string
  message?: string
  status: 'pending' | 'accepted' | 'rejected' | 'expired' | 'withdrawn'
  response_message?: string
  responded_at?: string
  created_at: string
  updated_at?: string
  expires_at?: string
  buyer: User
  seller: User
  vehicle: Vehicle
}

export interface Transaction {
  id: number
  offer_id: number
  vehicle_id: number
  buyer_id: number
  seller_id: number
  amount: string
  platform_fee: string
  seller_amount: string
  stripe_payment_intent_id?: string
  payment_method: string
  status: 'pending' | 'payment_pending' | 'paid' | 'completed' | 'cancelled' | 'refunded'
  escrow_released: boolean
  escrow_released_at?: string
  notes?: string
  cancellation_reason?: string
  created_at: string
  updated_at?: string
  completed_at?: string
  buyer: User
  seller: User
  vehicle: Vehicle
}

export interface Review {
  id: number
  transaction_id: number
  vehicle_id: number
  reviewer_id: number
  reviewee_id: number
  review_type: string
  rating: number
  title?: string
  comment?: string
  is_public: boolean
  is_verified: boolean
  created_at: string
  updated_at?: string
  reviewer: User
  reviewee: User
  vehicle: Vehicle
}

export interface SearchFilters {
  make?: string
  model?: string
  year_min?: number
  year_max?: number
  price_min?: number
  price_max?: number
  vehicle_type?: string
  condition?: string[]
  location?: string
  city?: string
  state?: string
  fuel_type?: string
  transmission?: string
  negotiable?: boolean
  search_term?: string
}

export interface SearchResponse {
  vehicles: Vehicle[]
  total: number
  page: number
  size: number
  total_pages: number
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  first_name: string
  last_name: string
  phone?: string
  location?: string
  role: 'buyer' | 'seller'
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface ApiError {
  detail: string | string[]
}

export type OfferStatus = 'pending' | 'accepted' | 'rejected' | 'expired' | 'withdrawn'

export interface VehicleCreate {
  make: string
  model: string
  year: number
  vehicle_type: 'car' | 'truck' | 'suv' | 'van' | 'motorcycle' | 'other'
  condition: 'excellent' | 'good' | 'fair' | 'poor'
  price: string
  negotiable: boolean
  mileage?: number
  fuel_type?: string
  transmission?: string
  body_type?: string
  color?: string
  vin?: string
  registration_number?: string
  location: string
  city?: string
  state?: string
  zip_code?: string
  title: string
  description?: string
}

export interface VehicleUpdate extends Partial<VehicleCreate> {
  status?: 'active' | 'pending' | 'sold' | 'inactive'
  is_featured?: boolean
}

export interface PaymentIntentResponse {
  client_secret: string
  payment_intent_id: string
}

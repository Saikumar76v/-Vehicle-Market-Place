import { api } from '@/store/authStore'
import { Review } from '@/types'

export const reviewService = {
  // Create review
  createReview: async (reviewData: {
    transaction_id: number
    reviewee_id: number
    review_type: string
    rating: number
    title?: string
    comment?: string
  }) => {
    const response = await api.post<Review>('/api/reviews/', reviewData)
    return response.data
  },

  // Get user reviews
  getUserReviews: async (userId: number, skip: number = 0, limit: number = 20) => {
    const response = await api.get<Review[]>(`/api/reviews/user/${userId}`, {
      params: { skip, limit }
    })
    return response.data
  },

  // Get user review summary
  getUserReviewSummary: async (userId: number) => {
    const response = await api.get(`/api/reviews/user/${userId}/summary`)
    return response.data
  },

  // Get vehicle reviews
  getVehicleReviews: async (vehicleId: number, skip: number = 0, limit: number = 20) => {
    const response = await api.get<Review[]>(`/api/reviews/vehicle/${vehicleId}`, {
      params: { skip, limit }
    })
    return response.data
  },

  // Get review by ID
  getReview: async (id: number) => {
    const response = await api.get<Review>(`/api/reviews/${id}`)
    return response.data
  },

  // Update review
  updateReview: async (id: number, reviewData: {
    rating?: number
    title?: string
    comment?: string
  }) => {
    const response = await api.put<Review>(`/api/reviews/${id}`, reviewData)
    return response.data
  },

  // Delete review
  deleteReview: async (id: number) => {
    await api.delete(`/api/reviews/${id}`)
  },
}

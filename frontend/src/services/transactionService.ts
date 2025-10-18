import { api } from '@/store/authStore'
import { Transaction, PaymentIntentResponse } from '@/types'

export const transactionService = {
  // Create transaction from offer
  createTransaction: async (offerId: number) => {
    const response = await api.post<Transaction>(`/api/transactions/${offerId}/create`)
    return response.data
  },

  // Create payment intent
  createPaymentIntent: async (transactionId: number) => {
    const response = await api.post<PaymentIntentResponse>('/api/transactions/payment-intent', {
      transaction_id: transactionId
    })
    return response.data
  },

  // Get user's purchases
  getMyPurchases: async (skip: number = 0, limit: number = 20) => {
    const response = await api.get<Transaction[]>('/api/transactions/my-purchases', {
      params: { skip, limit }
    })
    return response.data
  },

  // Get user's sales
  getMySales: async (skip: number = 0, limit: number = 20) => {
    const response = await api.get<Transaction[]>('/api/transactions/my-sales', {
      params: { skip, limit }
    })
    return response.data
  },

  // Get transaction by ID
  getTransaction: async (id: number) => {
    const response = await api.get<Transaction>(`/api/transactions/${id}`)
    return response.data
  },

  // Complete transaction
  completeTransaction: async (id: number) => {
    const response = await api.post<Transaction>(`/api/transactions/${id}/complete`)
    return response.data
  },

  // Cancel transaction
  cancelTransaction: async (id: number, reason?: string) => {
    const response = await api.post<Transaction>(`/api/transactions/${id}/cancel`, {
      cancellation_reason: reason
    })
    return response.data
  },
}

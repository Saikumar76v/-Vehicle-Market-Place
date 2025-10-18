import { api } from '@/store/authStore'
import { Offer } from '@/types'

export const offerService = {
  // Create offer
  createOffer: async (offerData: { vehicle_id: number; amount: string; message?: string }) => {
    const response = await api.post<Offer>('/api/offers/', offerData)
    return response.data
  },

  // Get sent offers
  getSentOffers: async (skip: number = 0, limit: number = 20) => {
    const response = await api.get<Offer[]>('/api/offers/sent', {
      params: { skip, limit }
    })
    return response.data
  },

  // Get received offers
  getReceivedOffers: async (skip: number = 0, limit: number = 20) => {
    const response = await api.get<Offer[]>('/api/offers/received', {
      params: { skip, limit }
    })
    return response.data
  },

  // Get offer by ID
  getOffer: async (id: number) => {
    const response = await api.get<Offer>(`/api/offers/${id}`)
    return response.data
  },

  // Update offer
  updateOffer: async (id: number, offerData: { amount?: string; message?: string }) => {
    const response = await api.put<Offer>(`/api/offers/${id}`, offerData)
    return response.data
  },

  // Accept offer
  acceptOffer: async (id: number, responseMessage?: string) => {
    const response = await api.post<Offer>(`/api/offers/${id}/accept`, {
      response_message: responseMessage
    })
    return response.data
  },

  // Reject offer
  rejectOffer: async (id: number, responseMessage?: string) => {
    const response = await api.post<Offer>(`/api/offers/${id}/reject`, {
      response_message: responseMessage
    })
    return response.data
  },

  // Withdraw offer
  withdrawOffer: async (id: number) => {
    const response = await api.post<Offer>(`/api/offers/${id}/withdraw`)
    return response.data
  },
}

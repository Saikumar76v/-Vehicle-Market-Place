import { api } from '@/store/authStore'
import { Vehicle, SearchFilters, SearchResponse } from '@/types'

export const vehicleService = {
  // Get all vehicles with search and filters
  searchVehicles: async (params: SearchFilters & { page?: number; size?: number; sort?: string }) => {
    const response = await api.get<SearchResponse>('/api/vehicles/search', { params })
    return response.data
  },

  // Get featured vehicles
  getFeaturedVehicles: async (limit: number = 10) => {
    const response = await api.get<Vehicle[]>('/api/vehicles/featured', {
      params: { limit }
    })
    return response.data
  },

  // Get vehicle by ID
  getVehicle: async (id: number) => {
    const response = await api.get<Vehicle>(`/api/vehicles/${id}`)
    return response.data
  },

  // Create vehicle listing
  createVehicle: async (vehicleData: Partial<Vehicle>) => {
    const response = await api.post<Vehicle>('/api/vehicles/', vehicleData)
    return response.data
  },

  // Update vehicle listing
  updateVehicle: async (id: number, vehicleData: Partial<Vehicle>) => {
    const response = await api.put<Vehicle>(`/api/vehicles/${id}`, vehicleData)
    return response.data
  },

  // Delete vehicle listing
  deleteVehicle: async (id: number) => {
    await api.delete(`/api/vehicles/${id}`)
  },

  // Get user's vehicles
  getMyVehicles: async (skip: number = 0, limit: number = 20) => {
    const response = await api.get<Vehicle[]>('/api/vehicles/my', {
      params: { skip, limit }
    })
    return response.data
  },

  // Upload vehicle images
  uploadImages: async (vehicleId: number, files: FileList) => {
    const formData = new FormData()
    Array.from(files).forEach(file => {
      formData.append('files', file)
    })
    
    const response = await api.post(`/api/vehicles/${vehicleId}/images`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  // Upload single vehicle image
  uploadVehicleImage: async (vehicleId: number, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await api.post(`/api/vehicles/${vehicleId}/images`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  // Delete vehicle image
  deleteVehicleImage: async (vehicleId: number, imageId: number) => {
    await api.delete(`/api/vehicles/${vehicleId}/images/${imageId}`)
  },

  // Get similar vehicles
  getSimilarVehicles: async (vehicleId: number, limit: number = 5) => {
    const response = await api.get<Vehicle[]>(`/api/vehicles/${vehicleId}/similar`, {
      params: { limit }
    })
    return response.data
  },
}

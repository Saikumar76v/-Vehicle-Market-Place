import { useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { MapPin, Calendar, Car, Fuel, Settings, Eye, Phone, Star } from 'lucide-react'
import { vehicleService } from '@/services/vehicleService'
import { offerService } from '@/services/offerService'
import { useAuthStore } from '@/store/authStore'
import { formatCurrency, getImageUrl, formatDate, capitalize } from '@/utils'
import toast from 'react-hot-toast'

export const VehicleDetailsPage = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { user, isAuthenticated } = useAuthStore()
  const [selectedImage, setSelectedImage] = useState(0)
  const [showOfferModal, setShowOfferModal] = useState(false)
  const [offerAmount, setOfferAmount] = useState('')
  const [offerMessage, setOfferMessage] = useState('')

  const vehicleId = id ? parseInt(id) : 0

  // Get vehicle details
  const { data: vehicle, isLoading, error } = useQuery({
    queryKey: ['vehicle', vehicleId],
    queryFn: () => vehicleService.getVehicle(vehicleId),
    enabled: !!vehicleId,
  })

  // Get similar vehicles
  const { data: similarVehicles } = useQuery({
    queryKey: ['similar-vehicles', vehicleId],
    queryFn: () => vehicleService.getSimilarVehicles(vehicleId, 4),
    enabled: !!vehicleId,
  })

  // Create offer mutation
  const createOfferMutation = useMutation({
    mutationFn: (data: { vehicle_id: number; amount: string; message?: string }) =>
      offerService.createOffer(data),
    onSuccess: () => {
      toast.success('Offer submitted successfully!')
      setShowOfferModal(false)
      setOfferAmount('')
      setOfferMessage('')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to submit offer')
    },
  })

  const handleSubmitOffer = () => {
    if (!isAuthenticated) {
      toast.error('Please sign in to make an offer')
      navigate('/login')
      return
    }

    if (!offerAmount || isNaN(parseFloat(offerAmount))) {
      toast.error('Please enter a valid offer amount')
      return
    }

    createOfferMutation.mutate({
      vehicle_id: vehicleId,
      amount: offerAmount,
      message: offerMessage,
    })
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading vehicle details...</p>
        </div>
      </div>
    )
  }

  if (error || !vehicle) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Vehicle Not Found</h1>
          <p className="text-gray-600 mb-4">
            The vehicle you're looking for doesn't exist or has been removed.
          </p>
          <Link
            to="/search"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700"
          >
            Browse Other Vehicles
          </Link>
        </div>
      </div>
    )
  }

  const images = vehicle.images?.length > 0 ? vehicle.images : [{ image_url: vehicle.main_image || '', id: 0, vehicle_id: vehicleId, is_main: true, order: 0, created_at: '' }]

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2">
            {/* Image Gallery */}
            <div className="bg-white rounded-lg shadow-sm overflow-hidden mb-6">
              <div className="aspect-w-16 aspect-h-10">
                <img
                  src={getImageUrl(images[selectedImage]?.image_url)}
                  alt={vehicle.title}
                  className="w-full h-96 object-cover"
                />
              </div>
              {images.length > 1 && (
                <div className="p-4 flex space-x-2 overflow-x-auto">
                  {images.map((image, index) => (
                    <button
                      key={image.id || index}
                      onClick={() => setSelectedImage(index)}
                      className={`flex-shrink-0 w-20 h-16 rounded-md overflow-hidden border-2 ${
                        selectedImage === index ? 'border-blue-500' : 'border-gray-200'
                      }`}
                    >
                      <img
                        src={getImageUrl(image.image_url)}
                        alt=""
                        className="w-full h-full object-cover"
                      />
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Vehicle Info */}
            <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
              <div className="flex items-center justify-between mb-4">
                <h1 className="text-3xl font-bold text-gray-900">
                  {vehicle.year} {vehicle.make} {vehicle.model}
                </h1>
                <div className="flex items-center space-x-2">
                  <Eye className="h-5 w-5 text-gray-400" />
                  <span className="text-sm text-gray-600">{vehicle.views_count} views</span>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                <div className="flex items-center text-gray-600">
                  <Calendar className="h-5 w-5 mr-2" />
                  <span>{vehicle.year}</span>
                </div>
                <div className="flex items-center text-gray-600">
                  <Car className="h-5 w-5 mr-2" />
                  <span>{capitalize(vehicle.vehicle_type)}</span>
                </div>
                {vehicle.fuel_type && (
                  <div className="flex items-center text-gray-600">
                    <Fuel className="h-5 w-5 mr-2" />
                    <span>{capitalize(vehicle.fuel_type)}</span>
                  </div>
                )}
                {vehicle.transmission && (
                  <div className="flex items-center text-gray-600">
                    <Settings className="h-5 w-5 mr-2" />
                    <span>{capitalize(vehicle.transmission)}</span>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6 text-sm">
                <div>
                  <span className="text-gray-500">Condition:</span>
                  <div className="font-medium capitalize">{vehicle.condition}</div>
                </div>
                <div>
                  <span className="text-gray-500">Mileage:</span>
                  <div className="font-medium">
                    {vehicle.mileage ? `${vehicle.mileage.toLocaleString()} mi` : 'N/A'}
                  </div>
                </div>
                <div>
                  <span className="text-gray-500">Color:</span>
                  <div className="font-medium">{vehicle.color || 'N/A'}</div>
                </div>
                <div>
                  <span className="text-gray-500">Location:</span>
                  <div className="font-medium">{vehicle.location}</div>
                </div>
              </div>

              {vehicle.description && (
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Description</h3>
                  <p className="text-gray-700 whitespace-pre-wrap">{vehicle.description}</p>
                </div>
              )}
            </div>

            {/* Seller Info */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Seller Information</h3>
              <div className="flex items-start space-x-4">
                <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-blue-600 font-semibold">
                    {vehicle.owner.first_name[0]}{vehicle.owner.last_name[0]}
                  </span>
                </div>
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-1">
                    <h4 className="font-medium text-gray-900">
                      {vehicle.owner.first_name} {vehicle.owner.last_name}
                    </h4>
                    {vehicle.owner.total_ratings > 0 && (
                      <div className="flex items-center text-sm text-gray-600">
                        <Star className="h-4 w-4 text-yellow-400 mr-1" />
                        <span>{(vehicle.owner.rating / 100).toFixed(1)}</span>
                        <span className="ml-1">({vehicle.owner.total_ratings} reviews)</span>
                      </div>
                    )}
                  </div>
                  {vehicle.owner.location && (
                    <div className="flex items-center text-sm text-gray-600 mb-2">
                      <MapPin className="h-4 w-4 mr-1" />
                      {vehicle.owner.location}
                    </div>
                  )}
                  <div className="text-sm text-gray-500">
                    Member since {formatDate(vehicle.owner.created_at)}
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm p-6 sticky top-8">
              <div className="text-3xl font-bold text-blue-600 mb-2">
                {formatCurrency(vehicle.price)}
              </div>
              {vehicle.negotiable && (
                <p className="text-sm text-gray-600 mb-4">Price is negotiable</p>
              )}

              {vehicle.status === 'active' && user?.id !== vehicle.owner_id && (
                <div className="space-y-3">
                  <button
                    onClick={() => setShowOfferModal(true)}
                    className="w-full bg-blue-600 text-white py-3 px-4 rounded-md font-medium hover:bg-blue-700 transition-colors"
                  >
                    Make an Offer
                  </button>
                  
                  {vehicle.owner.phone && (
                    <a
                      href={`tel:${vehicle.owner.phone}`}
                      className="w-full bg-green-600 text-white py-3 px-4 rounded-md font-medium hover:bg-green-700 transition-colors flex items-center justify-center"
                    >
                      <Phone className="h-5 w-5 mr-2" />
                      Call Seller
                    </a>
                  )}
                </div>
              )}

              {vehicle.status === 'sold' && (
                <div className="bg-red-100 text-red-800 py-3 px-4 rounded-md text-center font-medium">
                  This vehicle has been sold
                </div>
              )}

              {user?.id === vehicle.owner_id && (
                <div className="space-y-3">
                  <Link
                    to={`/vehicles/edit/${vehicle.id}`}
                    className="w-full bg-blue-600 text-white py-3 px-4 rounded-md font-medium hover:bg-blue-700 transition-colors block text-center"
                  >
                    Edit Listing
                  </Link>
                </div>
              )}

              <div className="mt-6 pt-6 border-t border-gray-200">
                <div className="text-sm text-gray-600 space-y-2">
                  <div className="flex justify-between">
                    <span>Listed:</span>
                    <span>{formatDate(vehicle.created_at)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Views:</span>
                    <span>{vehicle.views_count}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Similar Vehicles */}
        {similarVehicles && similarVehicles.length > 0 && (
          <div className="mt-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Similar Vehicles</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {similarVehicles.map((similarVehicle) => (
                <Link
                  key={similarVehicle.id}
                  to={`/vehicles/${similarVehicle.id}`}
                  className="group"
                >
                  <div className="bg-white rounded-lg shadow-sm overflow-hidden hover:shadow-lg transition-shadow">
                    <img
                      src={getImageUrl(similarVehicle.main_image)}
                      alt={similarVehicle.title}
                      className="w-full h-48 object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                    <div className="p-4">
                      <h3 className="font-semibold text-gray-900 mb-1 truncate">
                        {similarVehicle.year} {similarVehicle.make} {similarVehicle.model}
                      </h3>
                      <p className="text-xl font-bold text-blue-600">
                        {formatCurrency(similarVehicle.price)}
                      </p>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Offer Modal */}
      {showOfferModal && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Make an Offer
            </h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Offer Amount ($)
                </label>
                <input
                  type="number"
                  value={offerAmount}
                  onChange={(e) => setOfferAmount(e.target.value)}
                  placeholder="Enter your offer amount"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Message (Optional)
                </label>
                <textarea
                  value={offerMessage}
                  onChange={(e) => setOfferMessage(e.target.value)}
                  placeholder="Add a message to the seller..."
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>
            <div className="flex space-x-3 mt-6">
              <button
                onClick={() => setShowOfferModal(false)}
                className="flex-1 bg-gray-300 text-gray-700 py-2 px-4 rounded-md hover:bg-gray-400 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleSubmitOffer}
                disabled={createOfferMutation.isPending}
                className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors disabled:opacity-50"
              >
                {createOfferMutation.isPending ? 'Submitting...' : 'Submit Offer'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

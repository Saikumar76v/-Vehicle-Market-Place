import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { vehicleService } from '../../services/vehicleService';
import { Vehicle } from '../../types';

const ListingsPage: React.FC = () => {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | 'available' | 'sold'>('all');

  useEffect(() => {
    const loadVehicles = async () => {
      try {
        const data = await vehicleService.getMyVehicles();
        setVehicles(data);
      } catch (err) {
        setError('Failed to load your listings');
        console.error('Error loading vehicles:', err);
      } finally {
        setLoading(false);
      }
    };

    loadVehicles();
  }, []);

  const handleDeleteVehicle = async (vehicleId: number) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this listing? This action cannot be undone.'
    );
    
    if (!confirmed) return;

    try {
      await vehicleService.deleteVehicle(vehicleId);
      setVehicles(prev => prev.filter(v => v.id !== vehicleId));
    } catch (err) {
      console.error('Error deleting vehicle:', err);
      alert('Failed to delete listing. Please try again.');
    }
  };

  const filteredVehicles = vehicles.filter(vehicle => {
    if (filter === 'all') return true;
    if (filter === 'available') return vehicle.is_available;
    if (filter === 'sold') return !vehicle.is_available;
    return true;
  });

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-8"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="bg-white rounded-lg shadow">
                <div className="h-48 bg-gray-200 rounded-t-lg"></div>
                <div className="p-4 space-y-2">
                  <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                  <div className="h-4 bg-gray-200 rounded w-1/2"></div>
                  <div className="h-4 bg-gray-200 rounded w-1/4"></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">My Listings</h1>
          <p className="text-gray-600 mt-2">
            Manage your vehicle listings and track their performance.
          </p>
        </div>
        <Link
          to="/dashboard/vehicles/create"
          className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 flex items-center"
        >
          <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          Create New Listing
        </Link>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      {/* Filter Tabs */}
      <div className="flex space-x-1 mb-6">
        <button
          onClick={() => setFilter('all')}
          className={`px-4 py-2 text-sm font-medium rounded-md ${
            filter === 'all'
              ? 'bg-blue-100 text-blue-700'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          All ({vehicles.length})
        </button>
        <button
          onClick={() => setFilter('available')}
          className={`px-4 py-2 text-sm font-medium rounded-md ${
            filter === 'available'
              ? 'bg-blue-100 text-blue-700'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Available ({vehicles.filter(v => v.is_available).length})
        </button>
        <button
          onClick={() => setFilter('sold')}
          className={`px-4 py-2 text-sm font-medium rounded-md ${
            filter === 'sold'
              ? 'bg-blue-100 text-blue-700'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Sold ({vehicles.filter(v => !v.is_available).length})
        </button>
      </div>

      {/* Vehicles Grid */}
      {filteredVehicles.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredVehicles.map((vehicle) => (
            <div key={vehicle.id} className="bg-white rounded-lg shadow hover:shadow-md transition-shadow">
              {/* Vehicle Image */}
              <div className="relative h-48 bg-gray-200 rounded-t-lg overflow-hidden">
                {vehicle.images && vehicle.images.length > 0 ? (
                  <img
                    src={vehicle.images[0].image_url}
                    alt={`${vehicle.make} ${vehicle.model}`}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-gray-400">
                    <svg className="w-12 h-12" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                  </div>
                )}
                
                {/* Status Badge */}
                <div className="absolute top-2 left-2">
                  <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    vehicle.is_available 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {vehicle.is_available ? 'Available' : 'Sold'}
                  </span>
                </div>
              </div>

              {/* Vehicle Info */}
              <div className="p-4">
                <div className="mb-2">
                  <h3 className="text-lg font-semibold text-gray-900">
                    {vehicle.year} {vehicle.make} {vehicle.model}
                  </h3>
                  <p className="text-2xl font-bold text-blue-600">
                    ${vehicle.price.toLocaleString()}
                  </p>
                </div>

                <div className="space-y-1 text-sm text-gray-600 mb-4">
                  {vehicle.mileage && (
                    <p>{vehicle.mileage.toLocaleString()} miles</p>
                  )}
                  <p>{vehicle.fuel_type} • {vehicle.transmission}</p>
                  <p>{vehicle.location}</p>
                  <p className="text-xs text-gray-400">
                    Listed {new Date(vehicle.created_at).toLocaleDateString()}
                  </p>
                </div>

                {/* Action Buttons */}
                <div className="flex space-x-2">
                  <Link
                    to={`/vehicles/${vehicle.id}`}
                    className="flex-1 bg-gray-100 text-gray-700 px-3 py-2 rounded-md text-sm text-center hover:bg-gray-200 transition-colors"
                  >
                    View
                  </Link>
                  <Link
                    to={`/vehicles/${vehicle.id}/edit`}
                    className="flex-1 bg-blue-600 text-white px-3 py-2 rounded-md text-sm text-center hover:bg-blue-700 transition-colors"
                  >
                    Edit
                  </Link>
                  <button
                    onClick={() => handleDeleteVehicle(vehicle.id)}
                    className="px-3 py-2 bg-red-600 text-white rounded-md text-sm hover:bg-red-700 transition-colors"
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <svg className="w-16 h-16 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {filter === 'all' ? 'No listings yet' :
             filter === 'available' ? 'No available listings' :
             'No sold listings'}
          </h3>
          <p className="text-gray-500 mb-6">
            {filter === 'all' 
              ? "Create your first listing to start selling vehicles."
              : `You don't have any ${filter} listings.`
            }
          </p>
          {filter === 'all' && (
            <Link
              to="/vehicles/create"
              className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              Create Your First Listing
            </Link>
          )}
        </div>
      )}

      {/* Summary Stats */}
      {vehicles.length > 0 && (
        <div className="mt-12 bg-gray-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Summary</h3>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900">{vehicles.length}</p>
              <p className="text-sm text-gray-600">Total Listings</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-green-600">
                {vehicles.filter(v => v.is_available).length}
              </p>
              <p className="text-sm text-gray-600">Available</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-red-600">
                {vehicles.filter(v => !v.is_available).length}
              </p>
              <p className="text-sm text-gray-600">Sold</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-blue-600">
                ${Math.round(vehicles.reduce((sum, v) => sum + parseFloat(v.price), 0) / vehicles.length).toLocaleString()}
              </p>
              <p className="text-sm text-gray-600">Avg. Price</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ListingsPage;

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { offerService } from '../../services/offerService';
import { Offer, OfferStatus } from '../../types';

const OffersPage: React.FC = () => {
  const [offers, setOffers] = useState<Offer[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | OfferStatus>('all');
  const [actionLoading, setActionLoading] = useState<number | null>(null);

  useEffect(() => {
    const loadOffers = async () => {
      try {
        const data = await offerService.getSentOffers();
        setOffers(data);
      } catch (err) {
        setError('Failed to load offers');
        console.error('Error loading offers:', err);
      } finally {
        setLoading(false);
      }
    };

    loadOffers();
  }, []);

  const handleOfferAction = async (offerId: number, action: 'accept' | 'reject') => {
    setActionLoading(offerId);
    setError(null);

    try {
      const updatedOffer = action === 'accept' 
        ? await offerService.acceptOffer(offerId)
        : await offerService.rejectOffer(offerId);
      setOffers(prev => 
        prev.map(offer => 
          offer.id === offerId 
            ? { ...offer, status: updatedOffer.status, updated_at: updatedOffer.updated_at }
            : offer
        )
      );
    } catch (err) {
      setError(`Failed to ${action} offer. Please try again.`);
      console.error(`Error ${action}ing offer:`, err);
    } finally {
      setActionLoading(null);
    }
  };

  const filteredOffers = offers.filter(offer => {
    if (filter === 'all') return true;
    return offer.status === filter;
  });

  const getStatusColor = (status: OfferStatus) => {
    switch (status) {
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'accepted':
        return 'bg-green-100 text-green-800';
      case 'rejected':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-8"></div>
          <div className="space-y-4">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="bg-white p-6 rounded-lg shadow">
                <div className="flex items-center space-x-4">
                  <div className="w-16 h-16 bg-gray-200 rounded-lg"></div>
                  <div className="flex-grow space-y-2">
                    <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                    <div className="h-4 bg-gray-200 rounded w-1/2"></div>
                  </div>
                  <div className="h-8 bg-gray-200 rounded w-20"></div>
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
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Offers</h1>
        <p className="text-gray-600 mt-2">
          Manage offers received on your listings and offers you've made.
        </p>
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
          All ({offers.length})
        </button>
        <button
          onClick={() => setFilter('pending')}
          className={`px-4 py-2 text-sm font-medium rounded-md ${
            filter === 'pending'
              ? 'bg-blue-100 text-blue-700'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Pending ({offers.filter(o => o.status === 'pending').length})
        </button>
        <button
          onClick={() => setFilter('accepted')}
          className={`px-4 py-2 text-sm font-medium rounded-md ${
            filter === 'accepted'
              ? 'bg-blue-100 text-blue-700'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Accepted ({offers.filter(o => o.status === 'accepted').length})
        </button>
        <button
          onClick={() => setFilter('rejected')}
          className={`px-4 py-2 text-sm font-medium rounded-md ${
            filter === 'rejected'
              ? 'bg-blue-100 text-blue-700'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Rejected ({offers.filter(o => o.status === 'rejected').length})
        </button>
      </div>

      {/* Offers List */}
      {filteredOffers.length > 0 ? (
        <div className="space-y-4">
          {filteredOffers.map((offer) => (
            <div key={offer.id} className="bg-white p-6 rounded-lg shadow hover:shadow-md transition-shadow">
              <div className="flex items-start space-x-4">
                {/* Vehicle Image */}
                <div className="w-20 h-20 bg-gray-200 rounded-lg flex-shrink-0 overflow-hidden">
                  {offer.vehicle.images && offer.vehicle.images.length > 0 ? (
                    <img
                      src={offer.vehicle.images[0].image_url}
                      alt={`${offer.vehicle.make} ${offer.vehicle.model}`}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-gray-400">
                      <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                      </svg>
                    </div>
                  )}
                </div>

                {/* Offer Details */}
                <div className="flex-grow">
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        {offer.vehicle.year} {offer.vehicle.make} {offer.vehicle.model}
                      </h3>
                      <p className="text-gray-600">
                        Listed at ${offer.vehicle.price.toLocaleString()}
                      </p>
                    </div>
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(offer.status)}`}>
                      {offer.status.charAt(0).toUpperCase() + offer.status.slice(1)}
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                    <div>
                      <p className="text-sm text-gray-600">Offer Amount</p>
                      <p className="text-2xl font-bold text-blue-600">
                        ${offer.amount.toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Buyer</p>
                      <p className="font-medium text-gray-900">
                        {offer.buyer.first_name} {offer.buyer.last_name}
                      </p>
                      <p className="text-sm text-gray-500">{offer.buyer.email}</p>
                    </div>
                  </div>

                  {offer.message && (
                    <div className="mb-4">
                      <p className="text-sm text-gray-600 mb-1">Message</p>
                      <p className="text-sm text-gray-800 bg-gray-50 p-3 rounded">
                        {offer.message}
                      </p>
                    </div>
                  )}

                  <div className="flex items-center justify-between">
                    <div className="text-sm text-gray-500">
                      <p>Submitted {new Date(offer.created_at).toLocaleDateString()} at {new Date(offer.created_at).toLocaleTimeString()}</p>
                      {offer.updated_at !== offer.created_at && (
                        <p>Updated {new Date(offer.updated_at || offer.created_at).toLocaleDateString()} at {new Date(offer.updated_at || offer.created_at).toLocaleTimeString()}</p>
                      )}
                    </div>

                    {/* Action Buttons */}
                    <div className="flex items-center space-x-2">
                      <Link
                        to={`/vehicles/${offer.vehicle.id}`}
                        className="text-blue-600 hover:text-blue-700 text-sm font-medium"
                      >
                        View Vehicle
                      </Link>
                      
                      {offer.status === 'pending' && (
                        <>
                          <button
                            onClick={() => handleOfferAction(offer.id, 'accept')}
                            disabled={actionLoading === offer.id}
                            className="bg-green-600 text-white px-4 py-2 rounded-md text-sm hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            {actionLoading === offer.id ? 'Processing...' : 'Accept'}
                          </button>
                          <button
                            onClick={() => handleOfferAction(offer.id, 'reject')}
                            disabled={actionLoading === offer.id}
                            className="bg-red-600 text-white px-4 py-2 rounded-md text-sm hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            {actionLoading === offer.id ? 'Processing...' : 'Reject'}
                          </button>
                        </>
                      )}

                      {offer.status === 'accepted' && (
                        <Link
                          to={`/checkout/${offer.id}`}
                          className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm hover:bg-blue-700"
                        >
                          Proceed to Payment
                        </Link>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <svg className="w-16 h-16 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
          </svg>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {filter === 'all' ? 'No offers yet' :
             `No ${filter} offers`}
          </h3>
          <p className="text-gray-500 mb-6">
            {filter === 'all' 
              ? "When buyers make offers on your listings, they'll appear here."
              : `You don't have any ${filter} offers.`
            }
          </p>
          <Link
            to="/dashboard/listings"
            className="text-blue-600 hover:text-blue-700 font-medium"
          >
            View Your Listings
          </Link>
        </div>
      )}

      {/* Summary Stats */}
      {offers.length > 0 && (
        <div className="mt-12 bg-gray-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Offers Summary</h3>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900">{offers.length}</p>
              <p className="text-sm text-gray-600">Total Offers</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-yellow-600">
                {offers.filter(o => o.status === 'pending').length}
              </p>
              <p className="text-sm text-gray-600">Pending</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-green-600">
                {offers.filter(o => o.status === 'accepted').length}
              </p>
              <p className="text-sm text-gray-600">Accepted</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-blue-600">
                ${Math.round(offers.reduce((sum, o) => sum + parseFloat(o.amount), 0) / offers.length || 0).toLocaleString()}
              </p>
              <p className="text-sm text-gray-600">Avg. Offer</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default OffersPage;

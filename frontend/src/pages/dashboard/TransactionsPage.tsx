import React, { useState, useEffect } from 'react';
import { transactionService } from '../../services/transactionService';
import { Transaction } from '../../types';

const TransactionsPage: React.FC = () => {
  const [purchases, setPurchases] = useState<Transaction[]>([]);
  const [sales, setSales] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'purchases' | 'sales'>('purchases');

  useEffect(() => {
    const loadTransactions = async () => {
      try {
        setLoading(true);
        const [purchasesData, salesData] = await Promise.all([
          transactionService.getMyPurchases(),
          transactionService.getMySales()
        ]);
        setPurchases(purchasesData);
        setSales(salesData);
      } catch (err) {
        setError('Failed to load transactions');
        console.error('Error loading transactions:', err);
      } finally {
        setLoading(false);
      }
    };

    loadTransactions();
  }, []);

  const formatCurrency = (amount: string) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(parseFloat(amount));
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100';
      case 'pending':
      case 'payment_pending':
        return 'text-yellow-600 bg-yellow-100';
      case 'paid':
        return 'text-blue-600 bg-blue-100';
      case 'cancelled':
        return 'text-red-600 bg-red-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const TransactionCard: React.FC<{ transaction: Transaction }> = ({ transaction }) => (
    <div className="bg-white rounded-lg shadow-sm border p-6 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-lg font-semibold text-gray-900">
            {transaction.vehicle.make} {transaction.vehicle.model} {transaction.vehicle.year}
          </h3>
          <p className="text-sm text-gray-600">{transaction.vehicle.location}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(transaction.status)}`}>
          {transaction.status.replace('_', ' ').toUpperCase()}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <p className="text-sm text-gray-600">Amount</p>
          <p className="text-lg font-semibold text-green-600">{formatCurrency(transaction.amount)}</p>
        </div>
        <div>
          <p className="text-sm text-gray-600">Date</p>
          <p className="text-sm font-medium">{formatDate(transaction.created_at)}</p>
        </div>
      </div>

      <div className="border-t pt-4">
        <div className="flex justify-between items-center text-sm">
          <span className="text-gray-600">
            {activeTab === 'purchases' ? 'Seller:' : 'Buyer:'}
          </span>
          <span className="font-medium">
            {activeTab === 'purchases'
              ? `${transaction.seller.first_name} ${transaction.seller.last_name}`
              : `${transaction.buyer.first_name} ${transaction.buyer.last_name}`
            }
          </span>
        </div>
      </div>
    </div>
  );

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="text-center">Loading transactions...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="text-center text-red-600">{error}</div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">My Transactions</h1>
        <p className="text-gray-600">View your purchase and sales history</p>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 mb-6 bg-gray-100 p-1 rounded-lg">
        <button
          onClick={() => setActiveTab('purchases')}
          className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'purchases'
              ? 'bg-white text-gray-900 shadow-sm'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Purchases ({purchases.length})
        </button>
        <button
          onClick={() => setActiveTab('sales')}
          className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'sales'
              ? 'bg-white text-gray-900 shadow-sm'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Sales ({sales.length})
        </button>
      </div>

      {/* Transactions List */}
      <div className="space-y-4">
        {activeTab === 'purchases' ? (
          purchases.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500">No purchases found</p>
            </div>
          ) : (
            purchases.map((transaction) => (
              <TransactionCard key={transaction.id} transaction={transaction} />
            ))
          )
        ) : (
          sales.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500">No sales found</p>
            </div>
          ) : (
            sales.map((transaction) => (
              <TransactionCard key={transaction.id} transaction={transaction} />
            ))
          )
        )}
      </div>
    </div>
  );
};

export default TransactionsPage;
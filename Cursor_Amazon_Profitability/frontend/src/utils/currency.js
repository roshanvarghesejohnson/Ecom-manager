// Currency formatting utilities

const CURRENCY_SYMBOLS = {
  'USD': '$',
  'INR': '₹',
  'EUR': '€',
  'GBP': '£',
  'CAD': 'C$',
  'AUD': 'A$'
};

export const formatCurrency = (value, currency = 'USD') => {
  const symbol = CURRENCY_SYMBOLS[currency] || '$';
  
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value || 0).replace(/[A-Z]{3}/, symbol);
};

export const getCurrencySymbol = (currency = 'USD') => {
  return CURRENCY_SYMBOLS[currency] || '$';
};







# Frontend - Amazon Profitability Tracker

React frontend for the Amazon Profitability Tracker application.

## Setup

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

The application will be available at http://localhost:5173

## Build for Production

```bash
# Create production build
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
src/
├── components/     # Reusable UI components
├── pages/          # Page components
│   ├── Dashboard.jsx
│   ├── Upload.jsx
│   ├── Orders.jsx
│   ├── SKUs.jsx
│   └── Reports.jsx
├── services/       # API client
├── App.jsx         # Main app component
└── main.jsx        # Entry point
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Environment Variables

Create a `.env` file:
```
VITE_API_URL=http://localhost:8000/api
```

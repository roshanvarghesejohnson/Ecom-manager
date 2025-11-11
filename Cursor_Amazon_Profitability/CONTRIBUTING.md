# Contributing Guide

Thank you for your interest in improving the Amazon Profitability Tracker!

## Development Workflow

1. **Fork the repository** (if applicable)
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes**
4. **Test thoroughly**
5. **Commit your changes**: `git commit -m 'Add amazing feature'`
6. **Push to branch**: `git push origin feature/amazing-feature`

## Code Style

### Python (Backend)
- Follow PEP 8
- Use type hints where appropriate
- Document functions with docstrings
- Keep functions focused and small

### JavaScript/React (Frontend)
- Use functional components with hooks
- Follow React best practices
- Use meaningful variable names
- Keep components reusable

## Adding New Features

### Backend API Endpoints

1. Define schema in `app/api/schemas.py`
2. Add route in `app/api/routes.py`
3. Implement business logic in `app/services/`
4. Update API documentation

Example:
```python
# In schemas.py
class NewFeatureResponse(BaseModel):
    data: str
    
# In routes.py
@router.get("/new-feature", response_model=NewFeatureResponse)
async def new_feature(db: Session = Depends(get_db)):
    # Implementation
    pass
```

### Frontend Pages

1. Create component in `src/pages/`
2. Add route in `src/App.jsx`
3. Add navigation link in sidebar
4. Implement API calls in `src/services/api.js`

## Testing

### Backend
```bash
cd backend
pytest
```

### Frontend
```bash
cd frontend
npm test
```

## Adding New E-commerce Platforms

To add support for a new platform (e.g., Shopify, eBay):

1. **Create platform-specific processor** in `backend/app/services/`
```python
class ShopifyReportProcessor(ReportProcessor):
    async def _process_shopify_orders(self, file_path, report):
        # Implementation
        pass
```

2. **Update Report model** if needed
3. **Add platform option** in upload form
4. **Update documentation**

## Documentation

- Update README.md for user-facing changes
- Update SETUP.md for installation changes
- Add inline comments for complex logic
- Update API docs (FastAPI auto-generates from docstrings)

## Questions?

Feel free to open an issue for discussion before implementing major features.








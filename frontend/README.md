# AML Detection Frontend

A modern, responsive web interface for the Anti-Money Laundering Detection API.

## Features

- **Single Transaction Analysis**: Analyze individual transactions for suspicious activity
- **Batch Processing**: Process multiple transactions at once
- **CSV Upload**: Upload and analyze transaction data from CSV files
- **Graph Visualization**: View transaction networks and account relationships
- **Real-time API Status**: Monitor backend API connectivity
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## Getting Started

### Prerequisites

- Python 3.7+ (for the simple server)
- AML Detection Backend API running on `http://localhost:8000`

### Running the Frontend

1. **Option 1: Using Python Server (Recommended)**
   ```bash
   cd frontend
   python server.py
   ```
   The frontend will be available at `http://localhost:3000`

2. **Option 2: Using any HTTP Server**
   ```bash
   cd frontend
   # Using Python's built-in server
   python -m http.server 3000
   
   # Or using Node.js http-server (if installed)
   npx http-server -p 3000
   ```

3. **Option 3: Open directly in browser**
   Simply open `index.html` in your web browser (some features may be limited due to CORS)

## Usage

### Single Transaction Analysis

1. Navigate to the "Single Transaction" tab
2. Fill in the transaction details:
   - From Bank ID
   - Source Account
   - To Bank ID
   - Destination Account
   - Amount Received
   - Currency
   - Payment Format
3. Click "Load Sample Data" to populate with test data
4. Click "Analyze Transaction" to get results

### Batch Analysis

1. Go to the "Batch Analysis" tab
2. Add multiple transactions using the form
3. Click "Analyze Batch" to process all transactions
4. View results and switch to "Graph View" for visualization

### CSV Upload

1. Switch to the "CSV Upload" tab
2. Drag and drop a CSV file or click to browse
3. Ensure your CSV has the required columns:
   - From Bank
   - Account
   - To Bank
   - Account.1
   - Amount Received
   - Receiving Currency
   - Payment Format
4. View results and graph visualization

### Graph View

- Displays transaction networks after batch or CSV analysis
- Shows accounts as nodes with risk scores
- Shows transactions as connections with predictions
- Color-coded for easy identification:
  - Red: Suspicious transactions/high-risk accounts
  - Green: Normal transactions/low-risk accounts

## API Endpoints Used

- `GET /health` - API status check
- `GET /sample-data` - Load sample transaction data
- `POST /predict/single` - Single transaction prediction
- `POST /detect` - Batch transaction analysis with graph data
- `POST /predict/csv` - CSV file processing

## File Structure

```
frontend/
├── index.html          # Main HTML structure
├── styles.css          # CSS styling and responsive design
├── script.js           # JavaScript for API interactions
├── server.py           # Simple Python HTTP server
└── README.md           # This file
```

## Browser Compatibility

- Chrome 70+
- Firefox 65+
- Safari 12+
- Edge 79+

## Troubleshooting

### API Connection Issues

- Ensure the backend API is running on `http://localhost:8000`
- Check the API status indicator in the header
- Verify CORS is enabled on the backend (it should be by default)

### CSV Upload Issues

- Ensure your CSV has all required columns with exact names
- Check that numeric fields contain valid numbers
- Verify currency and payment format values match the allowed options

### Performance

- Large CSV files may take time to process
- Batch analysis is limited by backend processing capacity
- Graph visualization is simplified for performance

## Development

To modify the frontend:

1. Edit `index.html` for structure changes
2. Edit `styles.css` for styling modifications
3. Edit `script.js` for functionality updates
4. Test with the backend API running

The frontend uses vanilla HTML, CSS, and JavaScript with no external dependencies for maximum compatibility.

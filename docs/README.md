# AML Detection FastAPI Backend

This is a FastAPI backend for Anti-Money Laundering (AML) detection using the same preprocessing pipeline and XGBoost model from the Jupyter notebook.

## Features

- **Same Preprocessing**: Replicates the exact preprocessing steps from the notebook
- **XGBoost Model**: Uses the trained XGBoost model for predictions
- **Multiple Endpoints**: Single prediction, batch prediction, CSV upload, and graph-based detection
- **Input Validation**: Pydantic schemas for request/response validation
- **API Documentation**: Auto-generated Swagger/OpenAPI documentation
- **Error Handling**: Comprehensive error handling and validation
- **New Response Format**: Clean, structured output for each transaction
- **Graph-based Detection**: Network analysis with nodes (accounts) and edges (transactions)

## Project Structure

```
AMLmodel/
├── main.py                 # FastAPI application
├── model_handler.py        # Model loading and prediction logic
├── preprocessing.py        # Preprocessing pipeline (replicates notebook)
├── schemas.py             # Pydantic schemas for validation
├── requirements.txt       # Python dependencies
├── CIIS_model.joblib     # Trained XGBoost model
├── CIIS_model.pkl        # Alternative model format
├── HI-Small_Trans.csv    # Sample dataset
└── README.md             # This file
```

## Installation

1. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Ensure model files exist:**
   - `CIIS_model.joblib` (primary model file)
   - `CIIS_model.pkl` (alternative format)

## Running the API

### Development Mode

```bash
python main.py
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at:

- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### 1. Root Endpoint

- **GET** `/` - API information and available endpoints

### 2. Health Check

- **GET** `/health` - API health status and model loading status

### 3. Model Information

- **GET** `/model/info` - Information about the loaded model

### 4. Single Prediction

- **POST** `/predict/single` - Predict for a single transaction

**Request Body:**

```json
{
	"From Bank": 1,
	"Account": "ACC001",
	"To Bank": 2,
	"Account.1": "ACC002",
	"Amount Received": 1000.0,
	"Receiving Currency": "USD",
	"Payment Format": "ACH"
}
```

**Response:**

```json
{
	"transaction_id": "T00001",
	"sender": "1_ACC001",
	"receiver": "2_ACC002",
	"amount": 1000.0,
	"prediction": "normal",
	"anomaly_score": 0.15
}
```

### 5. Batch Prediction

- **POST** `/predict/batch` - Predict for multiple transactions

**Request Body:**

```json
{
	"transactions": [
		{
			"From Bank": 1,
			"Account": "ACC001",
			"To Bank": 2,
			"Account.1": "ACC002",
			"Amount Received": 1000.0,
			"Receiving Currency": "USD",
			"Payment Format": "ACH"
		}
	]
}
```

**Response:**

```json
{
	"transactions": [
		{
			"transaction_id": "T00001",
			"sender": "1_ACC001",
			"receiver": "2_ACC002",
			"amount": 1000.0,
			"prediction": "normal",
			"anomaly_score": 0.15
		}
	],
	"total_transactions": 1,
	"suspicious_count": 0,
	"normal_count": 1
}
```

### 6. Graph-based Detection ⭐ NEW!

- **POST** `/detect` - Detect AML patterns and return graph-based response

**Request Body:** Same as batch prediction

**Response:**

```json
{
	"nodes": [
		{ "id": "1_ACC001", "type": "account", "risk_score": 0.9 },
		{ "id": "2_ACC002", "type": "account", "risk_score": 0.2 }
	],
	"edges": [
		{
			"id": "T00001",
			"source": "1_ACC001",
			"target": "2_ACC002",
			"amount": 1000.0,
			"timestamp": "2025-08-30 10:15:00",
			"prediction": "suspicious",
			"anomaly_score": 0.87,
			"explanation": "Suspicious transaction pattern detected with high confidence"
		}
	]
}
```

### 7. CSV Upload (Graph-based Response) ⭐ UPDATED!

- **POST** `/predict/csv` - Upload CSV file for batch prediction

**CSV Format:**

```csv
From Bank,Account,To Bank,Account.1,Amount Received,Receiving Currency,Payment Format
1,ACC001,2,ACC002,1000.0,USD,ACH
3,ACC003,1,ACC001,2500.0,EUR,Wire
```

**Response:** Same graph-based format as `/detect` endpoint

```json
{
	"nodes": [
		{ "id": "1_ACC001", "type": "account", "risk_score": 0.9 },
		{ "id": "2_ACC002", "type": "account", "risk_score": 0.2 },
		{ "id": "3_ACC003", "type": "account", "risk_score": 0.6 }
	],
	"edges": [
		{
			"id": "T00001",
			"source": "1_ACC001",
			"target": "2_ACC002",
			"amount": 1000.0,
			"timestamp": "2025-08-30 10:15:00",
			"prediction": "suspicious",
			"anomaly_score": 0.87,
			"explanation": "Suspicious transaction pattern detected with high confidence"
		},
		{
			"id": "T00002",
			"source": "3_ACC003",
			"target": "1_ACC001",
			"amount": 2500.0,
			"timestamp": "2025-08-30 10:16:00",
			"prediction": "normal",
			"anomaly_score": 0.12,
			"explanation": "Normal transaction with low risk indicators"
		}
	]
}
```

### 8. Sample Data

- **GET** `/sample-data` - Get sample transaction data for testing

## Response Formats

### 1. Standard Transaction Response

Each transaction returns a clean, structured response with the following fields:

| Field            | Type   | Description                   | Example                  |
| ---------------- | ------ | ----------------------------- | ------------------------ |
| `transaction_id` | string | Unique transaction identifier | "T00001"                 |
| `sender`         | string | Sender account identifier     | "1_ACC001"               |
| `receiver`       | string | Receiver account identifier   | "2_ACC002"               |
| `amount`         | float  | Transaction amount            | 1000.0                   |
| `prediction`     | string | Prediction result             | "suspicious" or "normal" |
| `anomaly_score`  | float  | Anomaly score (0.0 to 1.0)    | 0.87                     |

### 2. Graph-based Response ⭐ NEW!

The `/detect` and `/predict/csv` endpoints return a complete network graph:

#### Nodes (Accounts)

| Field        | Type   | Description                  | Example    |
| ------------ | ------ | ---------------------------- | ---------- |
| `id`         | string | Unique account identifier    | "1_ACC001" |
| `type`       | string | Node type (always "account") | "account"  |
| `risk_score` | float  | Account risk score (0.0-1.0) | 0.9        |

#### Edges (Transactions)

| Field           | Type   | Description                | Example                       |
| --------------- | ------ | -------------------------- | ----------------------------- |
| `id`            | string | Transaction identifier     | "T00001"                      |
| `source`        | string | Source account ID          | "1_ACC001"                    |
| `target`        | string | Target account ID          | "2_ACC002"                    |
| `amount`        | float  | Transaction amount         | 1000.0                        |
| `timestamp`     | string | Transaction timestamp      | "2025-08-30 10:15:00"         |
| `prediction`    | string | Prediction result          | "suspicious" or "normal"      |
| `anomaly_score` | float  | Anomaly score (0.0-1.0)    | 0.87                          |
| `explanation`   | string | Human-readable explanation | "Suspicious pattern detected" |

## Preprocessing Pipeline

The API replicates the exact preprocessing from the notebook:

1. **Column Dropping**: Removes `Timestamp`, `Amount Paid`, `Payment Currency`
2. **Feature Engineering**:
   - Numerical features: `From Bank`, `To Bank`, `Amount Received`
   - Categorical features: `Account`, `Account.1`, `Receiving Currency`, `Payment Format`
3. **Transformation**:
   - Categorical: OrdinalEncoder with unknown value handling
   - Numerical: RobustScaler for robust scaling
4. **Model Prediction**: XGBoost classifier

## Testing the API

### Using curl

**Single Prediction:**

```bash
curl -X POST "http://localhost:8000/predict/single" \
     -H "Content-Type: application/json" \
     -d '{
       "From Bank": 1,
       "Account": "ACC001",
       "To Bank": 2,
       "Account.1": "ACC002",
       "Amount Received": 1000.0,
       "Receiving Currency": "USD",
       "Payment Format": "ACH"
     }'
```

**Graph-based Detection:**

```bash
curl -X POST "http://localhost:8000/detect" \
     -H "Content-Type: application/json" \
     -d '{
       "transactions": [
         {
           "From Bank": 1,
           "Account": "ACC001",
           "To Bank": 2,
           "Account.1": "ACC002",
           "Amount Received": 1000.0,
           "Receiving Currency": "USD",
           "Payment Format": "ACH"
         }
       ]
     }'
```

**Health Check:**

```bash
curl "http://localhost:8000/health"
```

### Using Python requests

```python
import requests
import json

# Graph-based detection
url = "http://localhost:8000/detect"
data = {
    "transactions": [
        {
            "From Bank": 1,
            "Account": "ACC001",
            "To Bank": 2,
            "Account.1": "ACC002",
            "Amount Received": 1000.0,
            "Receiving Currency": "USD",
            "Payment Format": "ACH"
        }
    ]
}

response = requests.post(url, json=data)
result = response.json()

print(f"Accounts: {len(result['nodes'])}")
print(f"Transactions: {len(result['edges'])}")

# Show account risk scores
for node in result['nodes']:
    print(f"Account {node['id']}: Risk Score {node['risk_score']}")

# Show transaction details
for edge in result['edges']:
    print(f"{edge['source']} -> {edge['target']}: {edge['prediction']}")
    print(f"  Explanation: {edge['explanation']}")
```

### Run the test script

```bash
python test_api.py
```

## Model Performance

Based on the notebook results:

- **Test AUC**: 0.964 (96.4%)
- **Test F1-Score**: 99.2%
- **Test Accuracy**: 99.2%
- **Test Precision**: 99.2%
- **Test Recall**: 99.2%

## Error Handling

The API includes comprehensive error handling:

- Input validation using Pydantic schemas
- Model loading status checks
- Preprocessing error handling
- Prediction error handling
- HTTP status codes for different error types

## CORS Support

The API includes CORS middleware to allow cross-origin requests from web applications.

## Dependencies

- **FastAPI**: Modern web framework for building APIs
- **XGBoost**: Gradient boosting framework for the ML model
- **scikit-learn**: Machine learning library for preprocessing
- **pandas**: Data manipulation and analysis
- **Pydantic**: Data validation using Python type annotations
- **uvicorn**: ASGI server for running FastAPI

## Troubleshooting

### Model Not Loading

- Ensure `CIIS_model.joblib` exists in the project directory
- Check file permissions
- Verify the model file is not corrupted

### Preprocessing Errors

- Ensure input data has the correct column names
- Check data types (numerical vs categorical)
- Verify no missing required columns

### Memory Issues

- For large CSV files, consider processing in chunks
- Monitor system memory usage
- Consider using streaming for very large files

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational and research purposes. Please ensure compliance with relevant data protection and privacy regulations when using this API in production.

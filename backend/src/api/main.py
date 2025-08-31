from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
import io
import json
from typing import List

from src.models.model_handler import AMLModelHandler
from src.api.schemas import (
    TransactionRequest, 
    BatchTransactionRequest, 
    TransactionResponse, 
    BatchTransactionResponse,
    GraphResponse,
    ModelInfoResponse,
    ErrorResponse
)

 
app = FastAPI(
    title="AML Detection API",
    description="Anti-Money Laundering Detection API using XGBoost model",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

 
model_handler = None

def get_model_handler():
    global model_handler
    if model_handler is None:
        model_handler = AMLModelHandler()
    return model_handler

@app.on_event("startup")
async def startup_event():
    
    print("Starting AML Detection API...")
    handler = get_model_handler()
    if not handler.is_loaded:
        print("Warning: Model could not be loaded. Some endpoints may not work properly.")

@app.get("/", response_model=dict)
async def root():
    
    return {
        "message": "AML Detection API",
        "version": "1.0.0",
        "description": "Anti-Money Laundering Detection using XGBoost",
        "endpoints": {
            "docs": "/docs",
            "model_info": "/model/info",
            "predict_single": "/predict/single",
            "predict_batch": "/predict/batch",
            "predict_csv": "/predict/csv",
            "detect": "/detect"
        }
    }

@app.get("/health", response_model=dict)
async def health_check():
    
    handler = get_model_handler()
    return {
        "status": "healthy",
        "model_loaded": handler.is_loaded,
        "timestamp": pd.Timestamp.now().isoformat()
    }

@app.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    
    try:
        handler = get_model_handler()
        info = handler.get_model_info()
        if "error" in info:
            raise HTTPException(status_code=500, detail=info["error"])
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/single", response_model=TransactionResponse)
async def predict_single(transaction: TransactionRequest):
    
    Predict whether a single transaction is suspicious.
    
    This endpoint takes a single transaction and returns a prediction
    with the new response format.
    
    try:
        
        transaction_dict = transaction.dict(by_alias=True)
        
        
        handler = get_model_handler()
        result = handler.predict_single(transaction_dict)
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/predict/batch", response_model=BatchTransactionResponse)
async def predict_batch(batch_request: BatchTransactionRequest):
    
    Predict for multiple transactions in a batch.
    
    This endpoint takes a list of transactions and returns predictions
    for all of them with the new response format.
    
    try:
        
        transactions = [t.dict(by_alias=True) for t in batch_request.transactions]
        
        
        handler = get_model_handler()
        results = handler.predict_batch(transactions)
        
        
        valid_results = [r for r in results if "error" not in r]
        error_count = len(results) - len(valid_results)
        
        if error_count > 0:
            print(f"Warning: {error_count} predictions failed out of {len(results)} transactions")
        
        
        if len(valid_results) == 0:
            raise HTTPException(status_code=500, detail="All predictions failed")
        
        # Count suspicious and normal transactions
        suspicious_count = sum(1 for r in results if r["prediction"] == "suspicious")
        normal_count = sum(1 for r in results if r["prediction"] == "normal")
        
        return BatchTransactionResponse(
            transactions=results,
            total_transactions=len(results),
            suspicious_count=suspicious_count,
            normal_count=normal_count
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")

@app.post("/detect", response_model=GraphResponse)
async def detect_aml(batch_request: BatchTransactionRequest):
    """
    Detect AML patterns and return a graph-based response.
    
    This endpoint takes a list of transactions and returns a complete graph
    with nodes (accounts) and edges (transactions) including risk scores
    and explanations.
    """
    try:
        # Convert Pydantic models to dicts
        transactions = [t.dict(by_alias=True) for t in batch_request.transactions]
        
        # Get graph-based predictions
        handler = get_model_handler()
        result = handler.predict_graph(transactions)
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AML detection failed: {str(e)}")

@app.post("/predict/csv", response_model=GraphResponse)
async def predict_csv(file: UploadFile = File(...)):
    """
    Predict for transactions uploaded as a CSV file and return a graph-based response.
    
    The CSV should have the same columns as the transaction schema:
    - From Bank
    - Account
    - To Bank
    - Account.1
    - Amount Received
    - Receiving Currency
    - Payment Format
    """
    try:
        # Check file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="File must be a CSV")
        
        # Read CSV file
        content = await file.read()
        df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        
        # Validate columns
        required_columns = [
            'From Bank', 'Account', 'To Bank', 'Account.1',
            'Amount Received', 'Receiving Currency', 'Payment Format'
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}"
            )
        
        # Convert DataFrame to list of dictionaries
        transactions = df.to_dict('records')
        
        # Get graph-based predictions
        handler = get_model_handler()
        result = handler.predict_graph(transactions)
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"CSV processing error: {error_details}")
        raise HTTPException(status_code=500, detail=f"CSV processing failed: {str(e)}")

@app.get("/sample-data")
async def get_sample_data():
    """Get sample transaction data for testing the API."""
    sample_data = {
        "From Bank": 1,
        "Account": "ACC001",
        "To Bank": 2,
        "Account.1": "ACC002",
        "Amount Received": 1000.0,
        "Receiving Currency": "USD",
        "Payment Format": "ACH"
    }
    
    return {
        "message": "Sample transaction data for testing",
        "data": sample_data,
        "usage": "Use this data with the /predict/single endpoint",
        "expected_response_format": {
            "transaction_id": "T00001",
            "sender": "1_ACC001",
            "receiver": "2_ACC002",
            "amount": 1000.0,
            "prediction": "normal",
            "anomaly_score": 0.15
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime

class PaymentFormat(str, Enum):
    
    ACH = "ACH"
    Wire = "Wire"
    Check = "Check"
    Cash = "Cash"
    Credit = "Credit"
    Debit = "Debit"
    Transfer = "Transfer"

class ReceivingCurrency(str, Enum):
    
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    JPY = "JPY"
    CAD = "CAD"
    AUD = "AUD"
    CHF = "CHF"
    CNY = "CNY"
    INR = "INR"
    BRL = "BRL"
    MXN = "MXN"
    KRW = "KRW"
    SGD = "SGD"
    HKD = "HKD"
    SEK = "SEK"

class TransactionRequest(BaseModel):
    
    from_bank: int = Field(..., description="Source bank ID", alias="From Bank")
    account: str = Field(..., description="Source account number", alias="Account")
    to_bank: int = Field(..., description="Destination bank ID", alias="To Bank")
    account_1: str = Field(..., description="Destination account number", alias="Account.1")
    amount_received: float = Field(..., description="Amount received", alias="Amount Received")
    receiving_currency: ReceivingCurrency = Field(..., description="Currency of received amount", alias="Receiving Currency")
    payment_format: PaymentFormat = Field(..., description="Payment method", alias="Payment Format")
    
    class Config:
        allow_population_by_field_name = True
        schema_extra = {
            "example": {
                "From Bank": 1,
                "Account": "ACC001",
                "To Bank": 2,
                "Account.1": "ACC002",
                "Amount Received": 1000.0,
                "Receiving Currency": "USD",
                "Payment Format": "ACH"
            }
        }

class BatchTransactionRequest(BaseModel):
    
    transactions: List[TransactionRequest] = Field(..., description="List of transactions to predict")
    
    class Config:
        schema_extra = {
            "example": {
                "transactions": [
                    {
                        "From Bank": 1,
                        "Account": "ACC001",
                        "To Bank": 2,
                        "Account.1": "ACC002",
                        "Amount Received": 1000.0,
                        "Receiving Currency": "USD",
                        "Payment Format": "ACH"
                    },
                    {
                        "From Bank": 3,
                        "Account": "ACC003",
                        "To Bank": 1,
                        "Account.1": "ACC001",
                        "Amount Received": 2500.0,
                        "Receiving Currency": "EUR",
                        "Payment Format": "Wire"
                    }
                ]
            }
        }

class TransactionResponse(BaseModel):
    
    transaction_id: str = Field(..., description="Unique transaction identifier")
    sender: str = Field(..., description="Sender account identifier")
    receiver: str = Field(..., description="Receiver account identifier")
    amount: float = Field(..., description="Transaction amount")
    prediction: str = Field(..., description="Prediction result: 'suspicious' or 'normal'")
    anomaly_score: float = Field(..., description="Anomaly score (0.0 to 1.0)")
    
    class Config:
        schema_extra = {
            "example": {
                "transaction_id": "T12345",
                "sender": "A001",
                "receiver": "B005",
                "amount": 5000.0,
                "prediction": "suspicious",
                "anomaly_score": 0.87
            }
        }

class BatchTransactionResponse(BaseModel):
    
    transactions: List[TransactionResponse] = Field(..., description="List of transaction results")
    total_transactions: int = Field(..., description="Total number of transactions processed")
    suspicious_count: int = Field(..., description="Number of suspicious transactions")
    normal_count: int = Field(..., description="Number of normal transactions")
    
    class Config:
        schema_extra = {
            "example": {
                "transactions": [
                    {
                        "transaction_id": "T12345",
                        "sender": "A001",
                        "receiver": "B005",
                        "amount": 5000.0,
                        "prediction": "suspicious",
                        "anomaly_score": 0.87
                    },
                    {
                        "transaction_id": "T12346",
                        "sender": "C002",
                        "receiver": "D008",
                        "amount": 1500.0,
                        "prediction": "normal",
                        "anomaly_score": 0.12
                    }
                ],
                "total_transactions": 2,
                "suspicious_count": 1,
                "normal_count": 1
            }
        }

 
class AccountNode(BaseModel):
    
    id: str = Field(..., description="Unique account identifier")
    type: str = Field(..., description="Type of node (always 'account')")
    risk_score: float = Field(..., description="Risk score for this account (0.0 to 1.0)")
    
    class Config:
        schema_extra = {
            "example": {
                "id": "A001",
                "type": "account",
                "risk_score": 0.9
            }
        }

class TransactionEdge(BaseModel):
    
    id: str = Field(..., description="Unique transaction identifier")
    source: str = Field(..., description="Source account ID")
    target: str = Field(..., description="Target account ID")
    amount: float = Field(..., description="Transaction amount")
    timestamp: str = Field(..., description="Transaction timestamp")
    prediction: str = Field(..., description="Prediction result: 'suspicious' or 'normal'")
    anomaly_score: float = Field(..., description="Anomaly score (0.0 to 1.0)")
    explanation: str = Field(..., description="Explanation for the prediction")
    
    class Config:
        schema_extra = {
            "example": {
                "id": "T12345",
                "source": "A001",
                "target": "B005",
                "amount": 5000.0,
                "timestamp": "2025-08-30 10:15:00",
                "prediction": "suspicious",
                "anomaly_score": 0.87,
                "explanation": "Smurfing pattern detected"
            }
        }

class GraphResponse(BaseModel):
    
    nodes: List[AccountNode] = Field(..., description="List of account nodes")
    edges: List[TransactionEdge] = Field(..., description="List of transaction edges")
    
    class Config:
        schema_extra = {
            "example": {
                "nodes": [
                    {"id": "A001", "type": "account", "risk_score": 0.9},
                    {"id": "B005", "type": "account", "risk_score": 0.2}
                ],
                "edges": [
                    {
                        "id": "T12345",
                        "source": "A001",
                        "target": "B005",
                        "amount": 5000.0,
                        "timestamp": "2025-08-30 10:15:00",
                        "prediction": "suspicious",
                        "anomaly_score": 0.87,
                        "explanation": "Smurfing pattern detected"
                    }
                ]
            }
        }

class ModelInfoResponse(BaseModel):
    
    model_type: str = Field(..., description="Type of the model")
    model_path: str = Field(..., description="Path to the model file")
    is_loaded: bool = Field(..., description="Whether the model is loaded")
    preprocessor_loaded: bool = Field(..., description="Whether the preprocessor is loaded")
    features: str = Field(..., description="Number of features the model expects")
    
    class Config:
        schema_extra = {
            "example": {
                "model_type": "XGBoost",
                "model_path": "CIIS_model.joblib",
                "is_loaded": True,
                "preprocessor_loaded": False,
                "features": "7"
            }
        }

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
    
    class Config:
        schema_extra = {
            "example": {
                "error": "Model not loaded",
                "detail": "The XGBoost model file could not be found or loaded"
            }
        }

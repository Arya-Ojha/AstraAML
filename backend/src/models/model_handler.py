import joblib
import pandas as pd
import numpy as np
from typing import Dict, List, Union
import os
from datetime import datetime
from src.utils.preprocessing import AMLPreprocessor

class AMLModelHandler:
    
    Handler for the AML XGBoost model.
    Loads the trained model and handles predictions.
    
    
    def __init__(self, model_path: str = None, preprocessor_path: str = None):
        
        Initialize the model handler.
        
        Args:
            model_path (str): Path to the trained XGBoost model
            preprocessor_path (str): Path to the saved preprocessor (optional)
        
        
        if model_path is None:
            
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            backend_dir = os.path.dirname(os.path.dirname(current_dir))
            self.model_path = os.path.join(backend_dir, "models", "CIIS_model.joblib")
        else:
            self.model_path = model_path
            
        self.preprocessor_path = preprocessor_path
        self.model = None
        self.preprocessor = AMLPreprocessor()
        self.is_loaded = False
        self.transaction_counter = 0
        
        
        self._load_model()
        if preprocessor_path and os.path.exists(preprocessor_path):
            self._load_preprocessor()
    
    def _load_model(self):
        
        try:
            print(f"Attempting to load model from: {self.model_path}")
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.is_loaded = True
                print(f"✅ Model loaded successfully from {self.model_path}")
            else:
                print(f"❌ Model file not found at {self.model_path}")
                print(f"Current working directory: {os.getcwd()}")
                print("Please ensure the model file exists or train a new model.")
                self.is_loaded = False
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            import traceback
            traceback.print_exc()
            self.is_loaded = False
    
    def _load_preprocessor(self):
        
        try:
            self.preprocessor.load_preprocessor(self.preprocessor_path)
            print(f"Preprocessor loaded successfully from {preprocessor_path}")
        except Exception as e:
            print(f"Error loading preprocessor: {e}")
    
    def _generate_transaction_id(self) -> str:
        
        self.transaction_counter += 1
        return f"T{str(self.transaction_counter).zfill(5)}"
    
    def _generate_explanation(self, prediction: int, anomaly_score: float, amount: float) -> str:
        
    if prediction == 1: 
            if anomaly_score > 0.8:
                if amount > 10000:
                    return "High-value suspicious transaction with strong anomaly indicators"
                else:
                    return "Suspicious transaction pattern detected with high confidence"
            elif anomaly_score > 0.6:
                return "Moderate risk transaction with suspicious characteristics"
            else:
                return "Low confidence suspicious transaction"
    else: 
            if anomaly_score < 0.2:
                return "Normal transaction with low risk indicators"
            else:
                return "Normal transaction with moderate risk indicators"
    
    def _calculate_account_risk_score(self, transactions: List[Dict], account_id: str) -> float:
        
        if not transactions:
            return 0.0
        
        account_transactions = []
        for tx in transactions:
            sender = f"{tx.get('From Bank', 'Unknown')}_{tx.get('Account', 'Unknown')}"
            receiver = f"{tx.get('To Bank', 'Unknown')}_{tx.get('Account.1', 'Unknown')}"
            
            if sender == account_id or receiver == account_id:
                account_transactions.append(tx)
        
        if not account_transactions:
            return 0.0
        
        
        total_amount = sum(tx.get('Amount Received', 0) for tx in account_transactions)
        avg_amount = total_amount / len(account_transactions)
        
        # Simple risk calculation - can be enhanced with more sophisticated logic
        if total_amount > 50000:
            risk_score = 0.8
        elif total_amount > 20000:
            risk_score = 0.6
        elif total_amount > 10000:
            risk_score = 0.4
        else:
            risk_score = 0.2
        
        return min(risk_score, 1.0)
    
    def predict_single(self, transaction_data: Dict) -> Dict:
        """
        Predict whether a single transaction is suspicious.
        
        Args:
            transaction_data (Dict): Dictionary containing transaction features
            
        Returns:
            Dict: Prediction results in the new format
        """
        if not self.is_loaded:
            return {"error": "Model not loaded"}
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame([transaction_data])
            
            # Preprocess the data
            if self.preprocessor.is_fitted:
                X_processed = self.preprocessor.transform(df)
            else:
                # If no preprocessor is loaded, use basic preprocessing
                X_processed = self._basic_preprocess(df)
            
            # Make prediction
            prediction = self.model.predict(X_processed)[0]
            probability = self.model.predict_proba(X_processed)[0][1]  # Probability of class 1 (suspicious)
            
            # Format response according to new schema
            return {
                "transaction_id": self._generate_transaction_id(),
                "sender": f"{transaction_data.get('From Bank', 'Unknown')}_{transaction_data.get('Account', 'Unknown')}",
                "receiver": f"{transaction_data.get('To Bank', 'Unknown')}_{transaction_data.get('Account.1', 'Unknown')}",
                "amount": float(transaction_data.get('Amount Received', 0.0)),
                "prediction": "suspicious" if prediction == 1 else "normal",
                "anomaly_score": float(probability)
            }
            
        except Exception as e:
            return {"error": f"Prediction failed: {str(e)}"}
    
    def predict_batch(self, transactions: List[Dict]) -> List[Dict]:
        """
        Predict for multiple transactions.
        
        Args:
            transactions (List[Dict]): List of transaction dictionaries
            
        Returns:
            List[Dict]: List of prediction results in the new format
        """
        if not self.is_loaded:
            return [{"error": "Model not loaded"} for _ in transactions]
        
        results = []
        for transaction in transactions:
            try:
                # Process each transaction individually to avoid batch failures
                result = self.predict_single(transaction)
                results.append(result)
            except Exception as e:
                # If individual prediction fails, add error for that transaction
                results.append({
                    "transaction_id": self._generate_transaction_id(),
                    "sender": f"{transaction.get('From Bank', 'Unknown')}_{transaction.get('Account', 'Unknown')}",
                    "receiver": f"{transaction.get('To Bank', 'Unknown')}_{transaction.get('Account.1', 'Unknown')}",
                    "amount": float(transaction.get('Amount Received', 0.0)),
                    "prediction": "normal",  # Default to normal on error
                    "anomaly_score": 0.0,
                    "error": f"Prediction failed: {str(e)}"
                })
        
        return results
    
    def predict_graph(self, transactions: List[Dict]) -> Dict:
        """
        Predict for multiple transactions and return a graph-based response.
        
        Args:
            transactions (List[Dict]): List of transaction dictionaries
            
        Returns:
            Dict: Graph response with nodes (accounts) and edges (transactions)
        """
        if not self.is_loaded:
            return {"error": "Model not loaded"}
        
        try:
            # Get basic predictions first
            basic_results = self.predict_batch(transactions)
            
            if any("error" in result for result in basic_results):
                return {"error": "Some predictions failed"}
            
            # Extract unique accounts
            accounts = set()
            for tx in transactions:
                sender = f"{tx.get('From Bank', 'Unknown')}_{tx.get('Account', 'Unknown')}"
                receiver = f"{tx.get('To Bank', 'Unknown')}_{tx.get('Account.1', 'Unknown')}"
                accounts.add(sender)
                accounts.add(receiver)
            
            # Calculate summary statistics
            suspicious_count = sum(1 for r in basic_results if r["prediction"] == "suspicious")
            normal_count = len(basic_results) - suspicious_count
            total_amount = sum(r["amount"] for r in basic_results)
            
            # Create nodes (accounts) with additional statistics
            nodes = []
            for account_id in accounts:
                # Calculate account-specific statistics
                account_transactions = [r for r in basic_results if r["sender"] == account_id or r["receiver"] == account_id]
                account_suspicious = sum(1 for r in account_transactions if r["prediction"] == "suspicious")
                account_total_amount = sum(r["amount"] for r in account_transactions)
                
                risk_score = self._calculate_account_risk_score(transactions, account_id)
                nodes.append({
                    "id": account_id,
                    "type": "account",
                    "risk_score": risk_score
                })
            
            # Create edges (transactions)
            edges = []
            for i, (tx, result) in enumerate(zip(transactions, basic_results)):
                explanation = self._generate_explanation(
                    1 if result["prediction"] == "suspicious" else 0,
                    result["anomaly_score"],
                    result["amount"]
                )
                
                edges.append({
                    "id": result["transaction_id"],
                    "source": result["sender"],
                    "target": result["receiver"],
                    "amount": result["amount"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "prediction": result["prediction"],
                    "anomaly_score": result["anomaly_score"],
                    "explanation": explanation
                })
            
            # Count high risk accounts (risk score > 0.5)
            high_risk_accounts = sum(1 for node in nodes if node["risk_score"] > 0.5)
            
            return {
                "nodes": nodes,
                "edges": edges,
                "summary": {
                    "total_transactions": len(basic_results),
                    "suspicious_count": suspicious_count,
                    "normal_count": normal_count,
                    "high_risk_accounts": high_risk_accounts,
                    "total_amount": total_amount
                }
            }
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Graph prediction error: {error_details}")
            return {"error": f"Graph prediction failed: {str(e)}"}
    
    def _basic_preprocess(self, df: pd.DataFrame) -> np.ndarray:
        """
        Basic preprocessing when no fitted preprocessor is available.
        This is a fallback method.
        """
        # Drop columns as done in the notebook
        cols_to_drop = ['Timestamp', 'Amount Paid', 'Payment Currency']
        df_processed = df.drop(columns=cols_to_drop, errors='ignore')
        
        # Handle missing values
        df_processed = df_processed.fillna({
            'From Bank': df_processed['From Bank'].median(),
            'To Bank': df_processed['To Bank'].median(),
            'Amount Received': df_processed['Amount Received'].median(),
            'Account': 'Unknown',
            'Account.1': 'Unknown',
            'Receiving Currency': 'Unknown',
            'Payment Format': 'Unknown'
        })
        
        # Convert categorical to numerical (simple encoding)
        for col in df_processed.select_dtypes(include="object").columns:
            df_processed[col] = df_processed[col].astype('category').cat.codes
        
        return df_processed.values
    
    def get_model_info(self) -> Dict:
        """Get information about the loaded model."""
        if not self.is_loaded:
            return {"error": "Model not loaded"}
        
        return {
            "model_type": "XGBoost",
            "model_path": self.model_path,
            "is_loaded": self.is_loaded,
            "preprocessor_loaded": self.preprocessor.is_fitted,
            "features": self.model.n_features_in_ if hasattr(self.model, 'n_features_in_') else "Unknown"
        }

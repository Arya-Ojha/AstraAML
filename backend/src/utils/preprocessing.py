import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler, OrdinalEncoder
from sklearn.compose import ColumnTransformer
import joblib
import os

class AMLPreprocessor:
    
    Preprocessor for Anti-Money Laundering (AML) transaction data.
    Replicates the exact preprocessing pipeline from the notebook.
    
    
    def __init__(self):
        self.transformer = None
        self.is_fitted = False
        
    def fit(self, X):
        
        Fit the preprocessing pipeline on the training data.
        
        Args:
            X (pd.DataFrame): Training data with features
        
        
        cols_to_drop = ['Timestamp', 'Amount Paid', 'Payment Currency']
        X_processed = X.drop(columns=cols_to_drop, errors='ignore')
        
        
        numerical_features = X_processed.select_dtypes(exclude="object").columns
        categorical_features = X_processed.select_dtypes(include="object").columns
        
        
        self.transformer = ColumnTransformer(transformers=[
            ("OrdinalEncoder", OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1), categorical_features),
            ("RobustScaler", RobustScaler(), numerical_features)
        ], remainder="passthrough")
        
        
        self.transformer.fit(X_processed)
        self.is_fitted = True
        
        return self
    
    def transform(self, X):
        
        Transform the input data using the fitted preprocessing pipeline.
        
        Args:
            X (pd.DataFrame): Input data to transform
            
        Returns:
            np.ndarray: Transformed data
        
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before calling transform")
        
        
        cols_to_drop = ['Timestamp', 'Amount Paid', 'Payment Currency']
        X_processed = X.drop(columns=cols_to_drop, errors='ignore')
        
        
        return self.transformer.transform(X_processed)
    
    def fit_transform(self, X):
        
        Fit the preprocessor and transform the data.
        
        Args:
            X (pd.DataFrame): Input data
            
        Returns:
            np.ndarray: Transformed data
        
        return self.fit(X).transform(X)
    
    def save_preprocessor(self, filepath):
        
        Save the fitted preprocessor to disk.
        
        Args:
            filepath (str): Path to save the preprocessor
        
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before saving")
        
        joblib.dump(self.transformer, filepath)
    
    def load_preprocessor(self, filepath):
        
        Load a fitted preprocessor from disk.
        
        Args:
            filepath (str): Path to the saved preprocessor
        
        if os.path.exists(filepath):
            self.transformer = joblib.load(filepath)
            self.is_fitted = True
        else:
            raise FileNotFoundError(f"Preprocessor file not found: {filepath}")

def create_sample_data():
    
    Create sample data structure for testing the API.
    This replicates the structure from the notebook.
    
    sample_data = {
        "From Bank": [1, 2, 3],
        "Account": ["ACC001", "ACC002", "ACC003"],
        "To Bank": [2, 3, 1],
        "Account.1": ["ACC002", "ACC003", "ACC001"],
        "Amount Received": [1000.0, 2500.0, 500.0],
        "Receiving Currency": ["USD", "EUR", "GBP"],
        "Payment Format": ["ACH", "Wire", "Check"]
    }
    return pd.DataFrame(sample_data)

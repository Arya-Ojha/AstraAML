 
 
Main entry point for the AML Detection API.
This file serves as the root-level entry point that imports and runs the FastAPI app.
 

import sys
import os

 
project_root = os.path.dirname(os.path.abspath(__file__))
backend_path = os.path.join(project_root, 'backend')

sys.path.insert(0, project_root)
sys.path.insert(0, backend_path)

from backend.src.api.main import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8000,
        reload=False,
        access_log=False,
        server_header=False,
        date_header=False
    )

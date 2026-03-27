import sys
import uvicorn
from app.main import app

if __name__ == "__main__":
    port = 8000
    if "--port" in sys.argv:
        idx = sys.argv.index("--port")
        if idx + 1 < len(sys.argv):
            port = int(sys.argv[idx + 1])
    
    uvicorn.run(app, host="127.0.0.1", port=port)

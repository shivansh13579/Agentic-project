from fastapi import FastAPI
import uvicorn

# Create the app
app = FastAPI()


@app.get("/")
def root():
    return {"message": "Test working - API is live!"}


@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}


# Only run if this file is executed directly
if __name__ == "__main__":
    # Method 1: Pass as string (recommended for reload)
    uvicorn.run("test_minimal:app", host="127.0.0.1", port=8000, reload=True)

    # OR Method 2: Pass app directly but without reload
    # uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)


















8. 













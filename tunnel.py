from pyngrok import ngrok
import sys

print("==================================================")
print("     FASTAPI NGROK PUBLIC URL GENERATOR")
print("==================================================")

# Optional: ask for authtoken only if user wants to override
auth_token = input("Paste your ngrok AuthToken (or press Enter to use saved token): ").strip()

if auth_token:
    try:
        ngrok.set_auth_token(auth_token)
        print("AuthToken saved successfully.")
    except Exception as e:
        print(f"Note: {e}")
        print("Continuing with previously saved token...\n")

try:
    # Open tunnel to local FastAPI server on port 8000
    print("\nConnecting tunnel to http://localhost:8000 ...")
    tunnel = ngrok.connect(8000)
    public_url = tunnel.public_url

    # Convert http:// to https:// if needed
    if public_url.startswith("http://"):
        public_url = public_url.replace("http://", "https://")

    print("\n" + "="*60)
    print(" YOUR PUBLIC ACCESS URL IS LIVE!")
    print("="*60)
    print(f" Public Base URL  : {public_url}")
    print(f" Public Swagger UI: {public_url}/docs")
    print(f" Public Predict   : {public_url}/predict")
    print("="*60)
    print("\nShare this link with your evaluators or faculty:")
    print(f"  {public_url}/docs")
    print("\n[NOTE] Keep this terminal and your FastAPI terminal open.")
    print("Press Enter to stop tunnel and exit.\n")

    input("Press Enter to stop tunnel and exit...")

except Exception as e:
    print("\nTunnel error:", e)
    print("Please make sure your FastAPI server is running on port 8000.")
    print("Run: uvicorn backend:app --reload --port 8000")

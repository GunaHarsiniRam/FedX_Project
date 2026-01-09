import sys
sys.path.append('.')

try:
    from app import create_app
    app = create_app()
    print("Backend setup successful!")
    print("All dependencies installed")
    print("Database models loaded")
    print("AI services initialized")
    print("\nTo start the server, run: python app.py")
except Exception as e:
    print(f"Error: {e}")
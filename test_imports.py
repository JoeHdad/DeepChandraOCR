"""Test script to verify imports work correctly."""
try:
    import main
    print("OK: main.py imports successfully")
    print("OK: FastAPI app created:", main.app is not None)
    print("OK: All imports successful")
except Exception as e:
    print(f"ERROR: Import error: {e}")
    exit(1)


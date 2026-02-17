import sys
import importlib

print(f"Python executable: {sys.executable}")
print(f"sys.path: {sys.path}")

try:
    import email_validator
    print(f"Successfully imported email_validator: {email_validator}")
    print(f"Version: {email_validator.__version__}")
except ImportError as e:
    print(f"Failed to import email_validator: {e}")

try:
    import dnspython
    print(f"Successfully imported dnspython: {dnspython}")
except ImportError as e:
    print(f"Failed to import dnspython: {e}")

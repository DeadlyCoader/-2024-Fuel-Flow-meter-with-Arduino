import subprocess
import sys

def install_packages():
    """Install necessary packages using pip."""
    packages = ['flask', 'flask-socketio', 'pyserial']
    subprocess.check_call([sys.executable, "-m", "pip", "install"] + packages)

def initialize_database():
    """Call the init_db function from db-init.py."""
    from db_init import init_db
    init_db()

if __name__ == "__main__":
    print("Installing required packages...")
    install_packages()

    print("Initializing database...")
    initialize_database()

    print("Setup complete!")

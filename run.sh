# 1. Activate venv
source au_result/bin/activate

# 2. Uninstall customtkinter
pip uninstall customtkinter -y

# 3. Install compatible packages
pip install -r requirements.txt

# 4. Run the app
python3 main.py
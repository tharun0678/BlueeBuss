FROM python
workdir /app/bus
copy requirements.txt .
run pip install -r requirements.txt 
copy . . 
cmd ["python","-u","app.py"]

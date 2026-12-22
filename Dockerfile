FROM python
workdir /app/bus
copy requrements.txt .
run pip install -r requrements.txt 
copy . . 
cmd ["python","app.py"]

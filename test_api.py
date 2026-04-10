import requests

# Test the FastAPI endpoint
url = "http://localhost:8000/recognize"

# Open the audio file
with open("d:/test.wav", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files)

print("Response status code:", response.status_code)
print("Response content:", response.json())

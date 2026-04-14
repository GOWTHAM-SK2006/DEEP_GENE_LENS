import requests

API_BASE = "http://localhost:8000"

def verify_clinical_workflow():
    print("--- Verifying Clinical API Workflow ---")
    
    # 1. Signup / Login to get token (assume dev user)
    # Using existing logic or dummy credentials if we don't have a token
    # For local verification, I'll bypass auth for simplicity if I can, 
    # but the endpoints are protected.
    # I'll create a dummy user and login.
    
    try:
        # Create user
        requests.post(f"{API_BASE}/api/auth/signup", json={"email": "clinical@test.com", "password": "password123"})
        # Login
        res = requests.post(f"{API_BASE}/api/auth/login", json={"email": "clinical@test.com", "password": "password123"})
        if res.status_code != 200:
            print(f"Login failed: {res.status_code} - {res.text}")
            return
        token = res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Upload DNA
        print("\n[Testing /upload-dna]")
        upload_data = {"name": "Test-Patient-01", "sequence_text": "ATGCGTGGA"} # Contains CGT and GGA
        res = requests.post(f"{API_BASE}/upload-dna", data=upload_data, headers=headers)
        accession = res.json()
        print(f"Accession Status: {res.status_code}")
        print(f"Accession ID: {accession.get('accession_id')}")
        
        # 3. Predict Disease
        print("\n[Testing /predict-disease]")
        dna_id = accession.get("accession_id")
        res = requests.post(f"{API_BASE}/predict-disease?dna_id={dna_id}", headers=headers)
        report = res.json()
        print(f"Report Status: {res.status_code}")
        print(f"Primary Finding: {report.get('primary_finding')}")
        print(f"Findings Count: {len(report.get('findings', []))}")
        print(f"Medical Style Description: {report.get('clinical_interpretation')}")
        
        # 4. History
        print("\n[Testing /history]")
        res = requests.get(f"{API_BASE}/history", headers=headers)
        history = res.json()
        print(f"History Count: {len(history)}")
        print(f"Last Report Conclusion: {history[0].get('conclusion')}")

    except Exception as e:
        print(f"Verification Failed: {e}")

if __name__ == "__main__":
    verify_clinical_workflow()

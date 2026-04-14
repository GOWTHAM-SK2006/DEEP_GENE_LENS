from backend.app.services.prediction import predict_disease_from_dna

def test_prediction():
    test_cases = [
        {
            "name": "Diabetes Test",
            "seq": "AACGTTAG", # Contains CGT
            "expected_partial": "Diabetes"
        },
        {
            "name": "Cancer Test",
            "seq": "TTGGAAAC", # Contains GGA
            "expected_partial": "oncogenic"
        },
        {
            "name": "Multi Pattern Test",
            "seq": "AACGTTAGTTGGAAAC", # Contains both CGT and GGA
            "expected_partial": "Multi-signal"
        },
        {
            "name": "Clean Test",
            "seq": "AAAAAAAAAA",
            "expected_partial": "No significant risk"
        }
    ]

    for case in test_cases:
        disease, confidence, version = predict_disease_from_dna(case["seq"])
        print(f"--- {case['name']} ---")
        print(f"Sequence: {case['seq']}")
        print(f"Result: {disease}")
        print(f"Confidence: {confidence}")
        print(f"Version: {version}\n")
        
        if case["expected_partial"].lower() in disease.lower():
            print("✅ Status: Pass")
        else:
            print("❌ Status: Fail")
        print()

if __name__ == "__main__":
    test_prediction()

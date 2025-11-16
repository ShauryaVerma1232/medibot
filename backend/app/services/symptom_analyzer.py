from ..models.symptom import SymptomList

def analyze_symptoms(symptoms: SymptomList) -> dict:
    # Very simple heuristic placeholder
    summary = {s.name: s.severity for s in symptoms.symptoms}
    return {"summary": summary, "recommendation": "See a clinician if symptoms worsen."}

from ..models.symptom import SymptomList

EMERGENCY_SYMPTOMS = {"chest pain", "difficulty breathing", "severe bleeding"}

def detect_emergency(symptoms: SymptomList) -> bool:
    names = {s.name.lower() for s in symptoms.symptoms}
    return bool(EMERGENCY_SYMPTOMS & names)

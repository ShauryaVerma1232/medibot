from ..services.symptom_analyzer import analyze_symptoms
from ..models.symptom import Symptom, SymptomList

def test_analyze():
    s = SymptomList(symptoms=[Symptom(name="cough", severity=2)])
    out = analyze_symptoms(s)
    assert "summary" in out

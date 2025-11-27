from datetime import datetime

class Patient:
    def __init__(self, name, age, symptom, severity):
        self.name = name
        self.age = age
        self.symptom = symptom
        self.severity = severity
        self.arrival_time = datetime.now()
        self.treatment_time = None

class EmergencyRoom:
    def __init__(self):
        # Store patients in a simple list
        self._waiting_list = []
        self.treated_history = []

    def add_patient(self, patient):
        # Add to waiting list
        self._waiting_list.append(patient)

    def get_waiting_list(self):
        # Return as-is (list preserves order of arrival)
        return self._waiting_list

    def get_treated_history(self):
        return self.treated_history

    def treat_patient(self):
        # If empty, return None
        if not self._waiting_list:
            return None
        # Sort by severity first, then arrival time
        self._waiting_list.sort(key=lambda p: (p.severity, p.arrival_time))
        patient = self._waiting_list.pop(0)
        patient.treatment_time = datetime.now()
        self.treated_history.append(patient)
        return patient

    def remove_patient(self, patient):
        """Safely remove a specific patient from the waiting list."""
        if patient in self._waiting_list:
            self._waiting_list.remove(patient)

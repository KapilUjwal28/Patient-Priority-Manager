from io import StringIO
import os
import csv
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, make_response
from hospital_queue import Patient, EmergencyRoom

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "secret123")
er = EmergencyRoom()


def calculate_estimated_waiting_time():
    treated = er.get_treated_history()
    if not treated:
        return 0

    total_wait = sum(
        (p.treatment_time.timestamp() - p.arrival_time.timestamp()) / 60
        for p in treated
    )
    avg_wait = total_wait / len(treated)
    return round(avg_wait * len(er.get_waiting_list()))


@app.route("/")
def index():
    return render_template(
        "index.html",
        patients=er.get_waiting_list(),
        treated_count=len(er.get_treated_history()),
        estimated_wait=calculate_estimated_waiting_time()
    )


@app.route("/add", methods=["POST"])
def add_patient():
    name = request.form["name"]
    age = request.form["age"]
    symptom = request.form["symptom"]
    severity = request.form["severity"]

    if not (name and age and symptom and severity):
        flash("All fields are required.", "error")
        return redirect(url_for("index"))

    try:
        age = int(age)
        severity = int(severity)
        if severity not in [1, 2, 3, 4, 5]:
            raise ValueError
    except ValueError:
        flash(
            "Age and severity must be valid numbers. Severity must be 1, 2, 3, 4 or 5.",
            "error"
        )
        return redirect(url_for("index"))

    patient = Patient(name, age, symptom, severity)
    er.add_patient(patient)

    # Sort the queue immediately after adding a new patient
    waiting = er.get_waiting_list()
    waiting.sort(key=lambda p: (p.severity, p.arrival_time))

    flash(f"Patient {name} added to queue!", "success-dark")
    return redirect(url_for("index"))


@app.route("/treat", methods=["POST"])
def treat_patient():
    patient = er.treat_patient()
    if patient:
        flash(f"Treated: {patient.name} - {patient.symptom}", "info-dark")
    else:
        flash("No patients in the queue.", "warning")
    return redirect(url_for("index"))


@app.route("/override", methods=["POST"])
def override_queue():
    waiting = er.get_waiting_list()
    if not waiting:
        flash("No patients in the queue to override.", "warning")
        return redirect(url_for("index"))

    # Update severity levels from modal form
    for i, patient in enumerate(waiting):
        severity_key = f"severity_{i}"
        if severity_key in request.form:
            try:
                new_severity = int(request.form[severity_key])
                if new_severity in [1, 2, 3, 4, 5]:
                    patient.severity = new_severity
            except ValueError:
                continue  # Ignore bad inputs

    # Re-sort queue after updating severities
    waiting.sort(key=lambda p: (p.severity, p.arrival_time))

    flash("Patient severities updated successfully!", "success-dark")
    return redirect(url_for("index"))


@app.route("/export_csv")
def export_csv():
    treated_history = er.get_treated_history()
    if not treated_history:
        flash("No treated patients to export.", "warning")
        return redirect(url_for("index"))

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Name', 'Age', 'Symptom', 'Severity', 'Arrival Time', 'Treatment Time'])

    for patient in treated_history:
        writer.writerow([
            patient.name,
            patient.age,
            patient.symptom,
            patient.severity,
            patient.arrival_time.strftime('%Y-%m-%d %H:%M:%S'),
            patient.treatment_time.strftime('%Y-%m-%d %H:%M:%S')
        ])

    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = (
        f'attachment; filename=treated_patients_'
        f'{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )
    return response


@app.route("/history")
def view_history():
    treated_history = er.get_treated_history()
    return render_template("history.html", treated_patients=treated_history)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
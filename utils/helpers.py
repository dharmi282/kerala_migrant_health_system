def calculate_bmi(height_cm, weight_kg):
    if not height_cm or height_cm <= 0 or not weight_kg or weight_kg <= 0:
        return 0.0, 'Unknown'
    
    height_m = height_cm / 100.0
    bmi = round(weight_kg / (height_m * height_m), 1)
    
    if bmi < 18.5:
        category = 'Underweight'
    elif 18.5 <= bmi < 24.9:
        category = 'Normal'
    elif 25.0 <= bmi < 29.9:
        category = 'Overweight'
    else:
        category = 'Obese'
        
    return bmi, category


def evaluate_health_alerts(worker):
    """
    Evaluates rule-based health decision support alerts for a worker profile.
    NOTE: Non-diagnostic helper alerts.
    """
    alerts = []
    
    # Check screenings if available
    latest_screening = None
    if hasattr(worker, 'screenings') and worker.screenings:
        latest_screening = sorted(worker.screenings, key=lambda s: s.screening_date, reverse=True)[0]
        
    if latest_screening:
        if latest_screening.bp_systolic >= 140 or latest_screening.bp_diastolic >= 90:
            alerts.append({
                'type': 'warning',
                'title': 'High Blood Pressure Alert',
                'message': f'Elevated BP reading ({latest_screening.bp_systolic}/{latest_screening.bp_diastolic} mmHg) recorded on {latest_screening.screening_date}. Please consult a healthcare professional.'
            })
            
        if latest_screening.blood_sugar >= 180:
            alerts.append({
                'type': 'warning',
                'title': 'High Blood Glucose Alert',
                'message': f'High blood glucose level ({latest_screening.blood_sugar} mg/dL) recorded on {latest_screening.screening_date}. Dietary caution & physician review recommended.'
            })
            
        if latest_screening.hemoglobin < 11.0:
            alerts.append({
                'type': 'info',
                'title': 'Low Hemoglobin / Anemia Screen Alert',
                'message': f'Hemoglobin level is {latest_screening.hemoglobin} g/dL. Iron-rich nutrition or medical checkup advised.'
            })
            
    # Check Vaccination status
    if worker.vaccination_status == 'Pending' or worker.vaccination_status == 'Partially Vaccinated':
        alerts.append({
            'type': 'primary',
            'title': 'Vaccination Dose Pending',
            'message': 'Your vaccination schedule is incomplete or has a pending booster dose. Visit a nearby Health Camp or PHC.'
        })

    # Check Allergies
    if worker.allergies and worker.allergies.lower() != 'none':
        alerts.append({
            'type': 'danger',
            'title': 'Critical Allergy Caution',
            'message': f'Registered Allergy: {worker.allergies}. Inform your doctor before taking prescribed medications.'
        })

    return alerts

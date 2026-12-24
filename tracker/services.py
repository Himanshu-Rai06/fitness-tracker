RATES = {'walking': 4, 'running': 10, 'cycling': 8, 'weightlifting': 5, 'swimming': 9, 'other': 6}


def minutes(seconds):
    return max(1, round(seconds / 60))


def calories(kind, seconds):
    return minutes(seconds) * RATES[kind]


def bmi(height_cm, weight_kg):
    if not height_cm or not weight_kg:
        return None
    value = round(float(weight_kg) / (height_cm / 100) ** 2, 1)
    label = ('Underweight' if value < 18.5 else 'Healthy' if value < 25
             else 'Overweight' if value < 30 else 'Obese')
    return f'{value} ({label})'

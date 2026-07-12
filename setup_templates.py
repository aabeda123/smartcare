import os

os.makedirs('templates', exist_ok=True)

templates = {
    'index.html': '''<!DOCTYPE html>
<html><head><title>SmartCare</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container text-center mt-5"><h1 class="text-primary mb-4">SmartCare MediPredict</h1>
<p class="lead">AI Powered Diabetes Prediction System</p>
<a href="/register" class="btn btn-success m-2">Register</a>
<a href="/login" class="btn btn-primary m-2">Login</a>
<a href="/doctor/login" class="btn btn-warning m-2">Doctor Login</a>
<a href="/admin/login" class="btn btn-danger m-2">Admin Login</a></div></body></html>''',

    'register.html': '''<!DOCTYPE html>
<html><head><title>Register</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card p-4 shadow mx-auto" style="max-width:500px"><h2 class="text-center text-success">Register</h2>
<form method="POST"><input class="form-control mt-2" name="name" placeholder="Full Name" required>
<input class="form-control mt-2" type="email" name="email" placeholder="Email" required>
<input class="form-control mt-2" type="password" name="password" placeholder="Password" required>
<button type="submit" class="btn btn-success w-100 mt-3">Register</button></form>
<p class="text-center mt-3">Already have an account? <a href="/login">Login</a></p></div></div></body></html>''',

    'login.html': '''<!DOCTYPE html>
<html><head><title>Login</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4 mx-auto" style="max-width:500px"><h2 class="text-center text-primary">Login</h2>
<form method="POST"><input class="form-control mt-2" type="email" name="email" placeholder="Email" required>
<input class="form-control mt-2" type="password" name="password" placeholder="Password" required>
<button class="btn btn-primary w-100 mt-3">Login</button></form>
<p class="text-center mt-3">New User? <a href="/register">Register</a></p></div></div></body></html>''',

    'dashboard.html': '''<!DOCTYPE html>
<html><head><title>Dashboard</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>Welcome {{ name }}</h2>
<div class="row"><div class="col-md-3"><div class="card p-4 text-center shadow"><h5>Total Predictions</h5><h2 class="text-primary">{{ total }}</h2></div></div></div>
<div class="row mt-4"><div class="col-md-4"><a href="/diabetes-form" class="btn btn-danger w-100">New Prediction</a></div>
<div class="col-md-4"><a href="/prediction-history" class="btn btn-info w-100">History</a></div>
<div class="col-md-4"><a href="/profile" class="btn btn-primary w-100">Profile</a></div></div>
<div class="row mt-3"><div class="col-md-4"><a href="/my-appointments" class="btn btn-success w-100">Appointments</a></div>
<div class="col-md-4"><a href="/book-appointment" class="btn btn-warning w-100">Book Appointment</a></div>
<div class="col-md-4"><a href="/logout" class="btn btn-danger w-100">Logout</a></div></div></div></body></html>''',

    'diabetes_form.html': '''<!DOCTYPE html>
<html><head><title>Prediction</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4 mx-auto" style="max-width:700px"><h2 class="text-center text-danger mb-4">Diabetes Prediction Form</h2>
<form method="POST"><input type="number" step="any" class="form-control mt-2" name="pregnancies" placeholder="Pregnancies" required>
<input type="number" step="any" class="form-control mt-2" name="glucose" placeholder="Glucose Level" required>
<input type="number" step="any" class="form-control mt-2" name="bloodpressure" placeholder="Blood Pressure" required>
<input type="number" step="any" class="form-control mt-2" name="skinthickness" placeholder="Skin Thickness" required>
<input type="number" step="any" class="form-control mt-2" name="insulin" placeholder="Insulin Level" required>
<input type="number" step="any" class="form-control mt-2" name="bmi" placeholder="BMI" required>
<input type="number" step="any" class="form-control mt-2" name="dpf" placeholder="Diabetes Pedigree Function" required>
<input type="number" step="any" class="form-control mt-2" name="age" placeholder="Age" required>
<button class="btn btn-danger w-100 mt-3">Predict</button></form></div></div></body></html>''',

    'prediction_result.html': '''<!DOCTYPE html>
<html><head><title>Result</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-5 text-center">
<h1>Prediction Result</h1>
{% if result == 1 %}<h2 class="text-danger">High Diabetes Risk Detected</h2><p>Please consult with a doctor for further evaluation.</p>{% else %}<h2 class="text-success">Normal - No Risk Detected</h2><p>Keep maintaining a healthy lifestyle!</p>{% endif %}
<div class="mt-4"><a href="/diabetes-form" class="btn btn-primary">Predict Again</a> <a href="/dashboard" class="btn btn-success">Dashboard</a></div></div></div></body></html>''',

    'prediction_history.html': '''<!DOCTYPE html>
<html><head><title>History</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>Prediction History</h2>
{% if predictions %}<table class="table table-bordered"><tr><th>Date</th><th>Glucose</th><th>BMI</th><th>Result</th></tr>
{% for p in predictions %}<tr><td>{{ p.date }}</td><td>{{ p.glucose }}</td><td>{{ p.bmi }}</td>
<td>{% if p.prediction == 1 %}<span class="badge bg-danger">High Risk</span>{% else %}<span class="badge bg-success">Normal</span>{% endif %}</td></tr>{% endfor %}</table>
{% else %}<div class="alert alert-info">No predictions yet</div>{% endif %}
<a href="/dashboard" class="btn btn-primary">Back</a></div></body></html>''',

    'profile.html': '''<!DOCTYPE html>
<html><head><title>Profile</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4"><h2>My Profile</h2>
<p><strong>Name:</strong> {{ patient.name }}</p>
<p><strong>Email:</strong> {{ patient.email }}</p>
<a href="/dashboard" class="btn btn-primary">Back</a></div></div></body></html>''',

    'book_appointment.html': '''<!DOCTYPE html>
<html><head><title>Book Appointment</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4">
<h2>Book an Appointment</h2>
<form method="POST"><input type="text" name="doctor" class="form-control mb-3" placeholder="Doctor Name" required>
<input type="date" name="date" class="form-control mb-3" required>
<button class="btn btn-primary">Book Appointment</button></form></div></div></body></html>''',

    'my_appointments.html': '''<!DOCTYPE html>
<html><head><title>My Appointments</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>My Appointments</h2>
{% if appointments %}{% for a in appointments %}<div class="card mb-3 p-3"><h5>Doctor: {{ a.doctor }}</h5>
<p><strong>Date:</strong> {{ a.date }}</p><p><strong>Status:</strong> <span class="badge bg-info">{{ a.status }}</span></p></div>{% endfor %}
{% else %}<div class="alert alert-info">No appointments yet. <a href="/book-appointment">Book one now!</a></div>{% endif %}
<a href="/dashboard" class="btn btn-primary">Back to Dashboard</a></div></body></html>''',

    'doctor_login.html': '''<!DOCTYPE html>
<html><head><title>Doctor Login</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4 col-md-6 mx-auto">
<h3 class="text-center text-primary">Doctor Login</h3>
<form method="POST"><input type="email" name="email" class="form-control mt-3" placeholder="Email" required>
<input type="password" name="password" class="form-control mt-3" placeholder="Password" required>
<button class="btn btn-primary w-100 mt-3">Login</button></form>
<hr><p class="text-center">New Doctor? <a href="/doctor/register">Register here</a></p></div></div></body></html>''',

    'doctor_register.html': '''<!DOCTYPE html>
<html><head><title>Doctor Register</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4 col-md-6 mx-auto">
<h3 class="text-center text-success">Doctor Registration</h3>
<form method="POST"><input type="text" name="name" class="form-control mt-3" placeholder="Full Name" required>
<input type="email" name="email" class="form-control mt-3" placeholder="Email" required>
<input type="password" name="password" class="form-control mt-3" placeholder="Password" required>
<button class="btn btn-success w-100 mt-3">Register</button></form>
<a href="/doctor/login" class="btn btn-primary w-100 mt-3">Back to Login</a></div></div></body></html>''',

    'doctor_dashboard.html': '''<!DOCTYPE html>
<html><head><title>Doctor Dashboard</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>Doctor Dashboard</h2>
<div class="row"><div class="col-md-4"><div class="card p-4 text-center shadow"><h5>Pending Appointments</h5><h2>{{ pending_appointments }}</h2></div></div>
<div class="col-md-4"><div class="card p-4 text-center shadow"><h5>Total Patients</h5><h2>{{ total_patients }}</h2></div></div></div>
<div class="mt-4"><a href="/doctor/patients" class="btn btn-primary">View Patients</a>
<a href="/doctor/appointments" class="btn btn-info">View Appointments</a>
<a href="/doctor/logout" class="btn btn-danger">Logout</a></div></div></body></html>''',

    'doctor_patients.html': '''<!DOCTYPE html>
<html><head><title>My Patients</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>My Patients</h2>
{% if patients %}<table class="table table-bordered"><tr><th>Name</th><th>Email</th></tr>
{% for p in patients %}<tr><td>{{ p.name }}</td><td>{{ p.email }}</td></tr>{% endfor %}</table>
{% else %}<div class="alert alert-info">No patients</div>{% endif %}
<a href="/doctor/dashboard" class="btn btn-primary">Back</a></div></body></html>''',

    'doctor_appointments.html': '''<!DOCTYPE html>
<html><head><title>Appointments</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>Appointment Requests</h2>
{% if appointments %}{% for a in appointments %}<div class="card mb-3 p-3"><h5>Patient: {{ a.email }}</h5>
<p><strong>Doctor:</strong> {{ a.doctor }}</p><p><strong>Date:</strong> {{ a.date }}</p></div>{% endfor %}
{% else %}<div class="alert alert-info">No appointment requests</div>{% endif %}
<a href="/doctor/dashboard" class="btn btn-primary">Back</a></div></body></html>''',

    'admin_login.html': '''<!DOCTYPE html>
<html><head><title>Admin Login</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><div class="card shadow p-4 mx-auto" style="max-width:500px">
<h3 class="text-center text-primary">Admin Login</h3>
<form method="POST"><input type="email" name="email" class="form-control mt-3" placeholder="Email" required>
<input type="password" name="password" class="form-control mt-3" placeholder="Password" required>
<button class="btn btn-primary w-100 mt-3">Login</button></form>
<p class="text-center mt-3 text-muted">Default: admin@smartcare.com / admin123</p></div></div></body></html>''',

    'admin_dashboard.html': '''<!DOCTYPE html>
<html><head><title>Admin Dashboard</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2 class="text-center mb-4">Admin Dashboard</h2>
<div class="row"><div class="col-md-4"><a href="/admin/patients" class="text-decoration-none">
<div class="card p-4 text-center shadow"><h5>Patients</h5><h2>{{ stats.total_patients }}</h2></div></a></div>
<div class="col-md-4"><a href="/admin/doctors" class="text-decoration-none">
<div class="card p-4 text-center shadow"><h5>Doctors</h5><h2>{{ stats.total_doctors }}</h2></div></a></div>
<div class="col-md-4"><a href="/admin/predictions" class="text-decoration-none">
<div class="card p-4 text-center shadow"><h5>Predictions</h5><h2>{{ stats.total_predictions }}</h2></div></a></div></div>
<div class="mt-4"><a href="/admin/appointments" class="btn btn-info">Appointments</a>
<a href="/admin/logout" class="btn btn-danger">Logout</a></div></div></body></html>''',

    'admin_patients.html': '''<!DOCTYPE html>
<html><head><title>Patients</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>All Patients</h2>
{% if patients %}<table class="table table-bordered table-striped"><thead class="table-primary"><tr><th>Name</th><th>Email</th></tr></thead>
<tbody>{% for p in patients %}<tr><td>{{ p.name }}</td><td>{{ p.email }}</td></tr>{% endfor %}</tbody></table>
{% else %}<div class="alert alert-info">No patients</div>{% endif %}
<a href="/admin/dashboard" class="btn btn-primary">Back</a></div></body></html>''',

    'admin_doctors.html': '''<!DOCTYPE html>
<html><head><title>Doctors</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>All Doctors</h2>
{% if doctors %}<table class="table table-bordered table-striped"><thead class="table-success"><tr><th>Name</th><th>Email</th></tr></thead>
<tbody>{% for d in doctors %}<tr><td>{{ d.name }}</td><td>{{ d.email }}</td></tr>{% endfor %}</tbody></table>
{% else %}<div class="alert alert-info">No doctors</div>{% endif %}
<a href="/admin/dashboard" class="btn btn-primary">Back</a></div></body></html>''',

    'admin_predictions.html': '''<!DOCTYPE html>
<html><head><title>Predictions</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>All Predictions</h2>
{% if predictions %}<table class="table table-bordered"><tr><th>Email</th><th>Glucose</th><th>BMI</th><th>Result</th></tr>
{% for p in predictions %}<tr><td>{{ p.email }}</td><td>{{ p.glucose }}</td><td>{{ p.bmi }}</td>
<td>{% if p.prediction == 1 %}<span class="badge bg-danger">High Risk</span>{% else %}<span class="badge bg-success">Normal</span>{% endif %}</td></tr>{% endfor %}</table>
{% else %}<div class="alert alert-info">No predictions</div>{% endif %}
<a href="/admin/dashboard" class="btn btn-primary">Back</a></div></body></html>''',

    'admin_appointments.html': '''<!DOCTYPE html>
<html><head><title>Appointments</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head><body class="bg-light"><div class="container mt-5"><h2>All Appointments</h2>
{% if appointments %}<table class="table table-bordered"><tr><th>Email</th><th>Doctor</th><th>Date</th><th>Status</th></tr>
{% for a in appointments %}<tr><td>{{ a.email }}</td><td>{{ a.doctor }}</td><td>{{ a.date }}</td><td>{{ a.status }}</td></tr>{% endfor %}</table>
{% else %}<div class="alert alert-info">No appointments</div>{% endif %}
<a href="/admin/dashboard" class="btn btn-primary">Back</a></div></body></html>''',
}

for filename, content in templates.items():
    with open(f'templates/{filename}', 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created templates/{filename}")

print(f"\nAll {len(templates)} templates created!")
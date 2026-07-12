from flask import Flask, render_template, request, redirect, session, jsonify
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
from flask import send_file
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId
import joblib
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import tempfile
from collections import Counter

app = Flask(__name__, template_folder="templates")

print("USING TEMPLATE FOLDER:", app.template_folder)

app.secret_key = "smartcare_secret"


# ================= DATABASE =================
client = MongoClient("mongodb://localhost:27017/")
db = client["smartcare"]

patients = db.patients
diabetes_forms = db.diabetes_forms
predictions = db.predictions
consultations = db.consultations
doctors = db.doctors
admins = db.admins
appointments = db.appointments
notifications = db.notifications
recommendations = db.recommendations


# ================= MODEL =================

class DiabetesModel:
    def predict(self, data):
        glucose = data[0][1]
        bmi = data[0][5]

        if glucose > 125 and bmi > 30:
            return [1]

        elif glucose > 150:
            return [1]

        else:
            return [0]


try:
    model = joblib.load("model.pkl")
    print("Model loaded successfully")
    print("Model type:", type(model))

except Exception as e:
    print("Model loading error:", e)
    model = None
# ================= HEALTH RECOMMENDATION SYSTEM =================

def get_health_recommendation(prediction):

    bmi = prediction.get("bmi",0)
    glucose = prediction.get("glucose",0)
    result = prediction.get("result",0)


    # BMI Category

    if bmi < 18.5:
        bmi_category = "Underweight"

    elif bmi < 25:
        bmi_category = "Normal"

    elif bmi < 30:
        bmi_category = "Overweight"

    else:
        bmi_category = "Obese"



    # Diet Recommendation

    if result == 1:

        diet = [
            "Reduce sugar and sweet foods",
            "Eat more vegetables and fiber",
            "Choose whole grains",
            "Avoid processed foods",
            "Drink enough water"
        ]

        exercise = [
            "30 minutes walking daily",
            "Light strength exercises",
            "Regular stretching"
        ]

    else:

        diet = [
            "Maintain balanced meals",
            "Include fruits and vegetables",
            "Eat protein-rich foods",
            "Avoid excessive junk food"
        ]

        exercise = [
            "Daily walking",
            "Yoga and stretching",
            "Regular physical activity"
        ]



    return {

        "bmi_category": bmi_category,

        "diet": diet,

        "exercise": exercise,

        "updated": datetime.now()

    }

# ================= DEFAULT ADMIN =================
if admins.count_documents({}) == 0:
    admins.insert_one({
        "name": "Admin",
        "email": "admin@smartcare.com",
        "password": "admin123"
    })

# ================= MODEL =================




try:
    model = joblib.load("model.pkl")
    print("Model loaded successfully")
except Exception as e:
    print("Model loading error:", e)
    model = None

# ================= HOME =================
@app.route('/')
def home():
    return render_template("index.html")
# ================= PATIENT REGISTRATION & LOGIN =================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email'].lower()
        if patients.find_one({"email": email}):
            return "Patient already exists"
        
        patients.insert_one({
            "name": request.form['name'],
            "email": email,
            "password": request.form['password'],
            "phone": request.form.get('phone', ''),
            "age": int(request.form.get('age', 0)) if request.form.get('age') else 0,
            "gender": request.form.get('gender', ''),
            "created_at": datetime.now()
        })
        return redirect('/login')
    return render_template("register.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        patient = patients.find_one({"email": request.form['email'].lower()})
        if patient and patient['password'] == request.form['password']:
            session['patient_id'] = str(patient['_id'])
            session['patient_email'] = patient['email']
            session['patient_name'] = patient['name']
            return redirect('/dashboard')
        return "Invalid credentials"
    return render_template("login.html")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# ================= PATIENT DASHBOARD =================

@app.route('/dashboard')
def dashboard():

    if 'patient_id' not in session:
        return redirect('/login')


    patient = patients.find_one(
        {"_id": ObjectId(session['patient_id'])}
    )


    # ================= LATEST PREDICTION =================

    latest_prediction = predictions.find_one(
        {"patient_id": session['patient_id']},
        sort=[("prediction_date", -1)]
    )


    # ================= STATISTICS =================

    total_predictions = predictions.count_documents(
        {"patient_id": session['patient_id']}
    )


    total_appointments = appointments.count_documents(
        {"patient_id": session['patient_id']}
    )


    total_consultations = consultations.count_documents(
        {"patient_id": session['patient_id']}
    )


    # ================= UNREAD NOTIFICATIONS =================

    unread_notifications = notifications.count_documents(
        {
            "patient_id": session['patient_id'],
            "is_read": False
        }
    )


    # ================= HEALTH INSIGHTS =================

    health_insights = None


    if latest_prediction:

        bmi = latest_prediction.get("bmi", 0)


        if bmi < 18.5:
            bmi_category = "Underweight"

        elif bmi < 25:
            bmi_category = "Normal"

        elif bmi < 30:
            bmi_category = "Overweight"

        else:
            bmi_category = "Obese"



        if latest_prediction.get("result") == 1:

            health_tips = [
                "Monitor your blood glucose regularly.",
                "Reduce sugary foods and drinks.",
                "Exercise regularly after consulting your doctor.",
                "Maintain a balanced diet."
            ]

        else:

            health_tips = [
                "Maintain a healthy lifestyle.",
                "Eat balanced meals.",
                "Stay physically active.",
                "Do regular health checkups."
            ]


        health_insights = {

            "bmi": bmi,

            "bmi_category": bmi_category,

            "tips": health_tips,

            "updated": latest_prediction.get("prediction_date")

        }



        # ================= CHART DATA =================

    prediction_history = list(
        predictions.find(
            {"patient_id": session['patient_id']}
        ).sort(
            "prediction_date",
            1
        )
    )


    chart_labels = []
    chart_data = []
    bmi_chart_data = []
    risk_chart_data = []


    for p in prediction_history:

        if p.get("prediction_date"):

            chart_labels.append(
                p["prediction_date"].strftime("%d-%m")
            )


        chart_data.append(
            p.get("glucose",0)
        )


        bmi_chart_data.append(
            p.get("bmi",0)
        )


        if p.get("result") == 1:

            risk_chart_data.append(1)

        else:

            risk_chart_data.append(0)



    # ================= RECENT APPOINTMENTS =================

    recent_appointments = list(

        appointments.find(
            {
                "patient_id": session['patient_id']
            }

        ).sort(
            "booked_date",
            -1
        ).limit(5)

    )



    for appointment in recent_appointments:


        try:

            doctor = doctors.find_one(
                {
                    "_id": ObjectId(
                        appointment["doctor_id"]
                    )
                }
            )


            appointment["doctor_name"] = (

                doctor["name"]

                if doctor

                else "Unknown Doctor"

            )


        except:

            appointment["doctor_name"] = "Unknown Doctor"




    # ================= LATEST CONSULTATION =================

    latest_consultation = consultations.find_one(

        {
            "patient_id": session['patient_id']
        },

        sort=[
            ("consultation_date",-1)
        ]

    )




    return render_template(

        "dashboard.html",
        patient=patient,
        latest_prediction=latest_prediction,
        total_predictions=total_predictions,
        total_appointments=total_appointments,
        total_consultations=total_consultations,
        unread_notifications=unread_notifications,
        health_insights=health_insights,

        chart_labels=chart_labels,

        chart_data=chart_data,

        bmi_chart_data=bmi_chart_data,

        risk_chart_data=risk_chart_data,

        recent_appointments=recent_appointments,

        latest_consultation=latest_consultation

    )

# ================= MONTHLY HEALTH REPORT =================

@app.route('/monthly-report')
def monthly_report():

    if 'patient_id' not in session:
        return redirect('/login')


    patient_id = session['patient_id']


    from datetime import datetime

    now = datetime.now()

    month = now.month
    year = now.year



    # Monthly predictions

    monthly_predictions = list(
        predictions.find(
            {
                "patient_id": patient_id,

                "prediction_date":{
                    "$gte": datetime(year, month, 1)
                }

            }
        )
    )



    total_month_predictions = len(monthly_predictions)



    glucose_values = [
        p.get("glucose",0)
        for p in monthly_predictions
    ]



    if glucose_values:

        average_glucose = round(
            sum(glucose_values)/len(glucose_values),
            2
        )

    else:

        average_glucose = 0



    latest_prediction = None

    if monthly_predictions:

        latest_prediction = sorted(
            monthly_predictions,
            key=lambda x:x.get("prediction_date"),
            reverse=True
        )[0]



    high_risk_count = len(
        [
            p for p in monthly_predictions
            if p.get("result")==1
        ]
    )



    normal_count = len(
        [
            p for p in monthly_predictions
            if p.get("result")==0
        ]
    )



    # Appointments

    total_month_appointments = appointments.count_documents(
        {
            "patient_id":patient_id,

            "booked_date":{
                "$gte":datetime(year,month,1)
            }

        }
    )



    total_consultations = consultations.count_documents(
        {
            "patient_id":patient_id
        }
    )



    return render_template(

        "monthly_report.html",

        total_month_predictions=total_month_predictions,

        average_glucose=average_glucose,

        latest_prediction=latest_prediction,

        high_risk_count=high_risk_count,

        normal_count=normal_count,

        total_month_appointments=total_month_appointments,

        total_consultations=total_consultations

    )
# ================= DOWNLOAD MONTHLY REPORT PDF =================

@app.route('/download-monthly-report')
def download_monthly_report():

    if 'patient_id' not in session:
        return redirect('/login')


    patient_id = session['patient_id']


    patient = patients.find_one(
        {
            "_id": ObjectId(patient_id)
        }
    )


    latest_prediction = predictions.find_one(
        {
            "patient_id": patient_id
        },
        sort=[
            ("prediction_date",-1)
        ]
    )


    total_predictions = predictions.count_documents(
        {
            "patient_id": patient_id
        }
    )


    high_risk = predictions.count_documents(
        {
            "patient_id": patient_id,
            "result":1
        }
    )


    normal = predictions.count_documents(
        {
            "patient_id": patient_id,
            "result":0
        }
    )


    pdf_buffer = BytesIO()


    pdf = canvas.Canvas(
        pdf_buffer,
        pagesize=letter
    )


    pdf.setTitle(
        "Monthly Health Report"
    )


    y = 750


    pdf.setFont(
        "Helvetica-Bold",
        18
    )


    pdf.drawString(
        180,
        y,
        "SmartCare MediPredict"
    )


    y -= 50


    pdf.setFont(
        "Helvetica",
        12
    )


    pdf.drawString(
        50,
        y,
        f"Patient Name: {patient.get('name','')}"
    )


    y -= 30


    pdf.drawString(
        50,
        y,
        f"Total Predictions: {total_predictions}"
    )


    y -= 30


    pdf.drawString(
        50,
        y,
        f"High Risk Results: {high_risk}"
    )


    y -= 30


    pdf.drawString(
        50,
        y,
        f"Normal Results: {normal}"
    )


    y -= 40



    if latest_prediction:


        pdf.drawString(
            50,
            y,
            "Latest Health Data:"
        )


        y -= 30


        pdf.drawString(
            70,
            y,
            f"Glucose: {latest_prediction.get('glucose')}"
        )


        y -= 25


        pdf.drawString(
            70,
            y,
            f"BMI: {latest_prediction.get('bmi')}"
        )


        y -= 25


        result = (
            "High Risk"
            if latest_prediction.get("result")==1
            else "Normal"
        )


        pdf.drawString(
            70,
            y,
            f"Result: {result}"
        )


    pdf.save()


    pdf_buffer.seek(0)


    return send_file(

        pdf_buffer,

        as_attachment=True,

        download_name="Monthly_Health_Report.pdf",

        mimetype="application/pdf"

    )
# ================= PATIENT PROFILE =================
@app.route('/profile')
def profile():
    if 'patient_id' not in session:
        return redirect('/login')
    
    patient = patients.find_one({"_id": ObjectId(session['patient_id'])})
    return render_template("profile.html", patient=patient)

@app.route('/profile/edit', methods=['GET', 'POST'])
def edit_profile():
    if 'patient_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':
        patients.update_one(
            {"_id": ObjectId(session['patient_id'])},
            {"$set": {
                "name": request.form['name'],
                "phone": request.form.get('phone', ''),
                "age": int(request.form.get('age', 0)) if request.form.get('age') else 0,
                "gender": request.form.get('gender', '')
            }}
        )
        session['patient_name'] = request.form['name']
        return redirect('/profile')
    
    patient = patients.find_one({"_id": ObjectId(session['patient_id'])})
    return render_template("edit_profile.html", patient=patient)

# ================= DIABETES FORM FILLING =================
@app.route('/diabetes-form', methods=['GET', 'POST'])
def diabetes_form():
    if 'patient_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':
        form_data = {
            "patient_id": session['patient_id'],
            "pregnancies": float(request.form['pregnancies']),
            "glucose": float(request.form['glucose']),
            "blood_pressure": float(request.form['bloodpressure']),
            "skin_thickness": float(request.form['skinthickness']),
            "insulin": float(request.form['insulin']),
            "bmi": float(request.form['bmi']),
            "diabetes_pedigree_function": float(request.form['dpf']),
            "age": float(request.form['age']),
            "filled_date": datetime.now()
        }
        result = diabetes_forms.insert_one(form_data)
        return redirect(f'/get-prediction/{result.inserted_id}')
    
    return render_template("diabetes_form.html")

# ================= PREDICTION =================
# ================= PREDICTION =================

@app.route('/get-prediction/<form_id>')
def get_prediction(form_id):

    if 'patient_id' not in session:
        return redirect('/login')


    form_data = diabetes_forms.find_one(
        {
            "_id": ObjectId(form_id)
        }
    )


    if not form_data or form_data['patient_id'] != session['patient_id']:
        return "Unauthorized", 403


    if model is None:
        return "Model not available", 500



    prediction_data = [

        form_data['pregnancies'],
        form_data['glucose'],
        form_data['blood_pressure'],
        form_data['skin_thickness'],
        form_data['insulin'],
        form_data['bmi'],
        form_data['diabetes_pedigree_function'],
        form_data['age']

    ]



    # AI Prediction

    result = model.predict([prediction_data])[0]



    # Save prediction

    pred_doc = {

        "patient_id": session['patient_id'],

        "form_id": form_id,

        "result": int(result),

        "glucose": form_data['glucose'],

        "bmi": form_data['bmi'],

        "age": form_data['age'],

        "prediction_date": datetime.now(),

        "status": "Diabetic" if result == 1 else "Non-Diabetic"

    }



    # Insert prediction

    inserted = predictions.insert_one(pred_doc)



    # Add inserted ID

    pred_doc["_id"] = inserted.inserted_id




    # ================= DIET & EXERCISE RECOMMENDATION =================


    recommendation = get_health_recommendation(pred_doc)



    recommendations.insert_one({

        "patient_id": session['patient_id'],

        "prediction_id": str(inserted.inserted_id),

        "bmi_category": recommendation["bmi_category"],

        "diet": recommendation["diet"],

        "exercise": recommendation["exercise"],

        "updated": recommendation["updated"]

    })




    return render_template(

        "prediction_result.html",

        result=result,

        prediction_data=pred_doc

    )

# ================= VIEW PREDICTION HISTORY =================
@app.route('/prediction-history')
def prediction_history():
    if 'patient_id' not in session:
        return redirect('/login')
    
    all_predictions = list(predictions.find({"patient_id": session['patient_id']}).sort("prediction_date", -1))
    return render_template("prediction_history.html", predictions=all_predictions)

@app.route('/download-report/<prediction_id>')
def download_report(prediction_id):

    if 'patient_id' not in session:
        return redirect('/login')

    prediction = predictions.find_one({
        "_id": ObjectId(prediction_id),
        "patient_id": session['patient_id']
    })

    if not prediction:
        return "Prediction not found."

    patient = patients.find_one({
        "_id": ObjectId(session['patient_id'])
    })

    form = diabetes_forms.find_one({
        "_id": ObjectId(prediction["form_id"])
    })

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")

    doc = SimpleDocTemplate(temp.name)

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>SmartCare MediPredict</b>", styles["Title"]))

    story.append(Paragraph("<br/>", styles["Normal"]))

    story.append(Paragraph(f"<b>Patient Name:</b> {patient['name']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Email:</b> {patient['email']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Gender:</b> {patient.get('gender','')}", styles["Normal"]))
    story.append(Paragraph(f"<b>Age:</b> {patient.get('age','')}", styles["Normal"]))

    story.append(Paragraph("<br/>", styles["Normal"]))

    story.append(Paragraph("<b>Diabetes Parameters</b>", styles["Heading2"]))

    story.append(Paragraph(f"Pregnancies : {form['pregnancies']}", styles["Normal"]))
    story.append(Paragraph(f"Glucose : {form['glucose']}", styles["Normal"]))
    story.append(Paragraph(f"Blood Pressure : {form['blood_pressure']}", styles["Normal"]))
    story.append(Paragraph(f"Skin Thickness : {form['skin_thickness']}", styles["Normal"]))
    story.append(Paragraph(f"Insulin : {form['insulin']}", styles["Normal"]))
    story.append(Paragraph(f"BMI : {form['bmi']}", styles["Normal"]))
    story.append(Paragraph(f"DPF : {form['diabetes_pedigree_function']}", styles["Normal"]))
    story.append(Paragraph(f"Age : {form['age']}", styles["Normal"]))

    story.append(Paragraph("<br/>", styles["Normal"]))

    result = "High Diabetes Risk" if prediction["result"] == 1 else "Normal"

    story.append(Paragraph(f"<b>Prediction Result:</b> {result}", styles["Heading2"]))

    if prediction["result"] == 1:
        recommendation = """
        • Consult a doctor.<br/>
        • Reduce sugar intake.<br/>
        • Exercise regularly.<br/>
        • Monitor blood glucose.
        """
    else:
        recommendation = """
        • Maintain a healthy lifestyle.<br/>
        • Exercise regularly.<br/>
        • Eat balanced meals.
        """

    story.append(Paragraph("<br/>", styles["Normal"]))
    story.append(Paragraph("<b>Recommendation</b>", styles["Heading2"]))
    story.append(Paragraph(recommendation, styles["Normal"]))

    story.append(Paragraph("<br/><br/>Generated by SmartCare MediPredict", styles["Italic"]))

    doc.build(story)

    return send_file(
        temp.name,
        as_attachment=True,
        download_name="Prediction_Report.pdf"
    )

# ================= BOOK APPOINTMENT =================
@app.route('/book-appointment', methods=['GET', 'POST'])
def book_appointment():
    if 'patient_id' not in session:
        return redirect('/login')
    
    all_doctors = list(doctors.find({}))
    
    if request.method == 'POST':
        appointments.insert_one({
            "patient_id": session['patient_id'],
            "doctor_id": request.form['doctor_id'],
            "appointment_date": request.form['appointment_date'],
            "reason": request.form.get('reason', ''),
            "status": "Pending",
            "booked_date": datetime.now()
        })
        return redirect('/my-appointments')
    
    return render_template("book_appointment.html", doctors=all_doctors)

# ================= VIEW APPOINTMENTS =================
@app.route('/my-appointments')
def my_appointments():
    if 'patient_id' not in session:
        return redirect('/login')
    
    patient_appointments = list(appointments.find({"patient_id": session['patient_id']}).sort("appointment_date", -1))
    for apt in patient_appointments:
        doctor = doctors.find_one({"_id": ObjectId(apt['doctor_id'])})
        apt['doctor_name'] = doctor['name'] if doctor else "Unknown"
    
    return render_template("my_appointments.html", appointments=patient_appointments)

# ================= CONSULTATIONS =================
@app.route('/consultations')
def consultations_view():
    if 'patient_id' not in session:
        return redirect('/login')
    
    patient_consultations = list(consultations.find({"patient_id": session['patient_id']}).sort("consultation_date", -1))
    for cons in patient_consultations:
        doctor = doctors.find_one({"_id": ObjectId(cons['doctor_id'])})
        cons['doctor_name'] = doctor['name'] if doctor else "Unknown"
    
    return render_template("consultations.html", consultations=patient_consultations)

# ================= DOCTOR REGISTRATION & LOGIN =================
@app.route('/doctor/register', methods=['GET', 'POST'])
def doctor_register():
    if request.method == 'POST':
        email = request.form['email'].lower()
        if doctors.find_one({"email": email}):
            return "Doctor already exists"
        
        doctors.insert_one({
            "name": request.form['name'],
            "email": email,
            "password": request.form['password'],
            "phone": request.form.get('phone', ''),
            "specialization": request.form.get('specialization', ''),
            "created_at": datetime.now()
        })
        return redirect('/doctor/login')
    
    return render_template("doctor_register.html")

@app.route('/doctor/login', methods=['GET', 'POST'])
def doctor_login():
    if request.method == 'POST':
        doctor = doctors.find_one({
            "email": request.form['email'].lower(),
            "password": request.form['password']
        })
        if doctor:
            session['doctor_id'] = str(doctor['_id'])
            session['doctor_email'] = doctor['email']
            session['doctor_name'] = doctor['name']
            return redirect('/doctor/dashboard')
        return "Invalid credentials"
    return render_template("doctor_login.html")

# ================= DOCTOR PROFILE =================
@app.route('/doctor/profile')
def doctor_profile():

    if 'doctor_id' not in session:
        return redirect('/doctor/login')

    doctor = doctors.find_one({
        "_id": ObjectId(session['doctor_id'])
    })

    return render_template(
        "doctor_profile.html",
        doctor=doctor
    )
# ================= DOCTOR EDIT PROFILE =================

@app.route('/doctor/profile/edit', methods=['GET', 'POST'])
def doctor_edit_profile():

    if 'doctor_id' not in session:
        return redirect('/doctor/login')

    doctor = doctors.find_one({
        "_id": ObjectId(session['doctor_id'])
    })

    if not doctor:
        return "Doctor not found"

    if request.method == "POST":

        update_data = {

            "name": request.form.get("name"),
            "phone": request.form.get("phone"),
            "specialization": request.form.get("specialization")

        }

        password = request.form.get("password")

        # Update password only if a new one is entered
        if password and password.strip() != "":
            update_data["password"] = password

        doctors.update_one(
            {
                "_id": ObjectId(session["doctor_id"])
            },
            {
                "$set": update_data
            }
        )

        # Update session name
        session["doctor_name"] = update_data["name"]

        return redirect("/doctor/profile")

    return render_template(
        "doctor_edit_profile.html",
        doctor=doctor
    )
# ================= DOCTOR DASHBOARD =================
@app.route('/doctor/dashboard')
def doctor_dashboard():

    if 'doctor_id' not in session:
        return redirect('/doctor/login')


    pending_appointments = appointments.count_documents({
        "doctor_id": session['doctor_id'],
        "status": "Pending"
    })


    doctor_patient_ids = appointments.distinct(
        "patient_id",
        {
            "doctor_id": session['doctor_id']
        }
    )


    total_patients = len(doctor_patient_ids)


    total_consultations = consultations.count_documents({
        "doctor_id": session['doctor_id']
    })


    # ================= PATIENT RISK OVERVIEW =================

    high_risk = 0
    normal = 0


    for patient_id in doctor_patient_ids:


        latest_prediction = predictions.find_one(

            {
                "patient_id": str(patient_id)
            },

            sort=[
                ("prediction_date",-1)
            ]

        )


        if latest_prediction:


            if latest_prediction.get("result") == 1:

                high_risk += 1


            else:

                normal += 1



    risk_labels = [
        "High Risk",
        "Normal"
    ]


    risk_data = [
        high_risk,
        normal
    ]



    return render_template(

        "doctor_dashboard.html",

        pending_appointments=pending_appointments,

        total_patients=total_patients,

        total_consultations=total_consultations,

        risk_labels=risk_labels,

        risk_data=risk_data

    )
# ================= DOCTOR SEND NOTIFICATION =================

@app.route('/doctor/send-notification', methods=['GET', 'POST'])
def doctor_send_notification():

    if 'doctor_id' not in session:
        return redirect('/doctor/login')


    if request.method == 'POST':

        notifications.insert_one({

            "patient_id": request.form['patient_id'],

            "doctor_id": session['doctor_id'],

            "title": request.form['title'],

            "message": request.form['message'],

            "is_read": False,

            "created_at": datetime.now()

        })


        return redirect('/doctor/dashboard')



    all_patients = list(patients.find())


    return render_template(
        "doctor_send_notification.html",
        patients=all_patients
    )

# ================= VIEW PATIENT RECORDS =================
@app.route('/doctor/patients')
def doctor_patients():
    if 'doctor_id' not in session:
        return redirect('/doctor/login')
    
    patient_ids = appointments.distinct("patient_id", {"doctor_id": session['doctor_id']})
    patient_list = [patients.find_one({"_id": ObjectId(pid)}) for pid in patient_ids]
    
    return render_template("doctor_patients.html", patients=patient_list)
# ================= VIEW PATIENT HEALTH INSIGHTS =================

@app.route('/doctor/patient/<patient_id>/insights')
def doctor_patient_insights(patient_id):

    if 'doctor_id' not in session:
        return redirect('/doctor/login')


    patient = patients.find_one(
        {
            "_id": ObjectId(patient_id)
        }
    )


    if not patient:
        return "Patient not found"



    latest_prediction = predictions.find_one(
        {
            "patient_id": patient_id
        },
        sort=[
            ("prediction_date",-1)
        ]
    )



    health_insights = None


    if latest_prediction:


        bmi = latest_prediction.get("bmi",0)



        if bmi < 18.5:

            bmi_category = "Underweight"


        elif bmi < 25:

            bmi_category = "Normal"


        elif bmi < 30:

            bmi_category = "Overweight"


        else:

            bmi_category = "Obese"




        if latest_prediction.get("result") == 1:


            health_tips = [

                "Monitor blood glucose regularly",

                "Reduce sugar intake",

                "Exercise regularly",

                "Follow doctor's advice"

            ]


        else:


            health_tips = [

                "Maintain healthy lifestyle",

                "Continue balanced diet",

                "Stay physically active"

            ]



        health_insights = {

            "bmi": bmi,

            "category": bmi_category,

            "tips": health_tips,

            "updated": latest_prediction.get("prediction_date")

        }



    return render_template(
        "doctor_patient_insights.html",

        patient=patient,

        latest_prediction=latest_prediction,

        health_insights=health_insights

    )

# ================= VIEW PATIENT PREDICTIONS =================
@app.route('/doctor/patient/<patient_id>/predictions')
def doctor_patient_predictions(patient_id):
    if 'doctor_id' not in session:
        return redirect('/doctor/login')
    
    if not appointments.find_one({"doctor_id": session['doctor_id'], "patient_id": patient_id}):
        return "Unauthorized", 403
    
    patient = patients.find_one({"_id": ObjectId(patient_id)})
    patient_predictions = list(predictions.find({"patient_id": patient_id}).sort("prediction_date", -1))
    
    return render_template("doctor_patient_predictions.html", patient=patient, predictions=patient_predictions)

# ================= ADD CONSULTATION & PRESCRIPTION =================
@app.route('/doctor/add-consultation/<patient_id>', methods=['GET', 'POST'])
def add_consultation(patient_id):
    if 'doctor_id' not in session:
        return redirect('/doctor/login')
    
    if not appointments.find_one({"doctor_id": session['doctor_id'], "patient_id": patient_id}):
        return "Unauthorized", 403
    
    if request.method == 'POST':
        consultations.insert_one({
            "patient_id": patient_id,
            "doctor_id": session['doctor_id'],
            "diagnosis": request.form['diagnosis'],
            "prescription": request.form['prescription'],
            "notes": request.form.get('notes', ''),
            "consultation_date": datetime.now()
        })
        notifications.insert_one({
    "patient_id": patient_id,
    "doctor_id": session['doctor_id'],
    "title": "New Consultation",
    "message": "Your doctor has added a new consultation and prescription.",
    "is_read": False,
    "created_at": datetime.now()
})
        return redirect(f'/doctor/patient/{patient_id}/predictions')
    
    patient = patients.find_one({"_id": ObjectId(patient_id)})
    return render_template("add_consultation.html", patient=patient)
# ================= HEALTH RECOMMENDATION =================

@app.route('/health-recommendation')
def health_recommendation():

    if 'patient_id' not in session:
        return redirect('/login')


    patient_id = session['patient_id']


    recommendation = recommendations.find_one(
        {
            "patient_id": str(patient_id)
        },
        sort=[
            ("updated",-1)
        ]
    )


    return render_template(
        "health_recommendation.html",
        recommendation=recommendation
    )
# ================= DOWNLOAD HEALTH RECOMMENDATION PDF =================

@app.route('/download-recommendation')
def download_recommendation():

    if 'patient_id' not in session:
        return redirect('/login')

    recommendation = recommendations.find_one(
        {
            "patient_id": session['patient_id']
        },
        sort=[("updated", -1)]
    )

    if not recommendation:
        return "No recommendation available."

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")

    doc = SimpleDocTemplate(temp.name)

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>SmartCare MediPredict</b>", styles['Title']))
    story.append(Paragraph("Diet & Exercise Recommendation", styles['Heading2']))
    story.append(Paragraph("<br/>", styles['Normal']))

    story.append(Paragraph("<b>Diet Plan:</b>", styles['Heading3']))
    story.append(Paragraph(recommendation.get("diet", "N/A"), styles['BodyText']))
    story.append(Paragraph("<br/>", styles['Normal']))

    story.append(Paragraph("<b>Exercise Plan:</b>", styles['Heading3']))
    story.append(Paragraph(recommendation.get("exercise", "N/A"), styles['BodyText']))
    story.append(Paragraph("<br/>", styles['Normal']))

    story.append(Paragraph("<b>Health Tips:</b>", styles['Heading3']))
    story.append(Paragraph(recommendation.get("tips", "N/A"), styles['BodyText']))
    story.append(Paragraph("<br/>", styles['Normal']))

    story.append(
        Paragraph(
            "<b>Updated:</b> {}".format(recommendation.get("updated")),
            styles['Normal']
        )
    )

    doc.build(story)

    return send_file(
        temp.name,
        as_attachment=True,
        download_name="Health_Recommendation.pdf"
    )
# ================= PATIENT NOTIFICATIONS =================

@app.route('/notifications')
def patient_notifications():

    if 'patient_id' not in session:
        return redirect('/login')


    patient_notifications = list(
        notifications.find(
            {
                "patient_id": session['patient_id']
            }
        ).sort(
            "created_at",
            -1
        )
    )


    for note in patient_notifications:

        try:
            doctor = doctors.find_one(
                {
                    "_id": ObjectId(note["doctor_id"])
                }
            )

            note["doctor_name"] = doctor["name"] if doctor else "Unknown"

        except:
            note["doctor_name"] = "Unknown"



    return render_template(
        "notifications.html",
        notifications=patient_notifications
    )
# ================= MARK NOTIFICATION READ =================

# ================= MARK NOTIFICATION READ =================

@app.route('/notification/read/<notification_id>')
def read_notification(notification_id):

    if 'patient_id' not in session:
        return redirect('/login')


    notifications.update_one(

        {
            "_id": ObjectId(notification_id),
            "patient_id": session['patient_id']
        },

        {
            "$set":{
                "is_read": True
            }
        }

    )


    return redirect('/notifications')

# ================= MANAGE APPOINTMENTS =================
@app.route('/doctor/appointments')
def doctor_appointments():
    if 'doctor_id' not in session:
        return redirect('/doctor/login')
    
    doctor_appointments_list = list(appointments.find({"doctor_id": session['doctor_id']}).sort("appointment_date", -1))
    
    for apt in doctor_appointments_list:
        patient = patients.find_one({"_id": ObjectId(apt['patient_id'])})
        apt['patient_name'] = patient['name'] if patient else "Unknown"
    
    return render_template("doctor_appointments.html", appointments=doctor_appointments_list)

@app.route('/doctor/appointment/<apt_id>/approve', methods=['POST'])
def approve_appointment(apt_id):
    if 'doctor_id' not in session:
        return redirect('/doctor/login')
    
    appointments.update_one(
        {"_id": ObjectId(apt_id), "doctor_id": session['doctor_id']},
        {"$set": {"status": "Approved"}}
    )
    return redirect('/doctor/appointments')

@app.route('/doctor/appointment/<apt_id>/reject', methods=['POST'])
def reject_appointment(apt_id):
    if 'doctor_id' not in session:
        return redirect('/doctor/login')
    
    appointments.update_one(
        {"_id": ObjectId(apt_id), "doctor_id": session['doctor_id']},
        {"$set": {"status": "Rejected"}}
    )
    return redirect('/doctor/appointments')


@app.route('/doctor/logout')
def doctor_logout():
    session.pop('doctor_id', None)
    session.pop('doctor_email', None)
    session.pop('doctor_name', None)
    return redirect('/doctor/login')
# ================= DOCTOR VIEW PATIENT RECOMMENDATION =================

@app.route('/doctor/patient/<patient_id>/recommendation')
def doctor_patient_recommendation(patient_id):

    if 'doctor_id' not in session:
        return redirect('/doctor/login')

    patient = patients.find_one(
        {"_id": ObjectId(patient_id)}
    )

    recommendation = recommendations.find_one(
        {"patient_id": patient_id},
        sort=[("updated", -1)]
    )

    return render_template(
        "doctor_patient_recommendation.html",
        patient=patient,
        recommendation=recommendation
    )

# ================= ADMIN LOGIN =================
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin = admins.find_one({
            "email": request.form['email'],
            "password": request.form['password']
        })
        if admin:
            session['admin_id'] = str(admin['_id'])
            session['admin_email'] = admin['email']
            return redirect('/admin/dashboard')
        return "Invalid credentials"
    return render_template("admin_login.html")

# ================= ADMIN DASHBOARD =================
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect('/admin/login')
    
    stats = {
        "total_patients": patients.count_documents({}),
        "total_doctors": doctors.count_documents({}),
        "total_predictions": predictions.count_documents({}),
        "total_consultations": consultations.count_documents({}),
        "total_appointments": appointments.count_documents({})
    }
    
    return render_template("admin_dashboard.html", stats=stats)

# ================= ADMIN - MANAGE DOCTORS =================
# ================= ADMIN - MANAGE DOCTORS =================
@app.route('/admin/doctors')
def admin_doctors():

    if 'admin_id' not in session:
        return redirect('/admin/login')

    search = request.args.get("search", "").strip().lower()

    if search:

        all_doctors = []

        for doctor in doctors.find():

            name = doctor.get("name", "").lower()
            email = doctor.get("email", "").lower()

            if search in name or search in email:
                all_doctors.append(doctor)

    else:

        all_doctors = list(doctors.find())

    return render_template(
        "admin_doctors.html",
        doctors=all_doctors,
        search=search
    )

# ================= ADMIN - ADD DOCTOR =================
@app.route('/admin/doctor/add', methods=['GET', 'POST'])
def admin_add_doctor():

    if 'admin_id' not in session:
        return redirect('/admin/login')

    if request.method == 'POST':

        doctor = {
            "name": request.form['name'],
            "email": request.form['email'],
            "password": request.form['password'],
            "phone": request.form.get('phone'),
            "specialization": request.form.get('specialization')
        }

        # check duplicate email
        if doctors.find_one({"email": doctor["email"]}):
            return "Doctor email already exists."

        doctors.insert_one(doctor)

        return redirect('/admin/doctors')

    return render_template("admin_add_doctor.html")
# ================= DELETE DOCTOR =================
@app.route('/admin/doctor/<doctor_id>/delete', methods=['POST'])
def admin_delete_doctor(doctor_id):

    if 'admin_id' not in session:
        return redirect('/admin/login')

    doctors.delete_one({
        "_id": ObjectId(doctor_id)
    })

    return redirect('/admin/doctors')

# ================= ADMIN - MANAGE PATIENTS =================
# ================= ADMIN - MANAGE PATIENTS =================
@app.route('/admin/patients')
def admin_patients():

    if 'admin_id' not in session:
        return redirect('/admin/login')

    search = request.args.get("search", "").strip().lower()

    if search:
        all_patients = []

        for patient in patients.find():

            name = patient.get("name", "").lower()
            email = patient.get("email", "").lower()

            if search in name or search in email:
                all_patients.append(patient)

    else:
        all_patients = list(patients.find())

    return render_template(
        "admin_patients.html",
        patients=all_patients,
        search=search
    )

# ================= ADMIN - ADD PATIENT =================
@app.route('/admin/patient/add', methods=['GET', 'POST'])
def admin_add_patient():

    if 'admin_id' not in session:
        return redirect('/admin/login')

    if request.method == 'POST':

        patient = {
            "name": request.form['name'],
            "email": request.form['email'],
            "password": request.form['password'],
            "phone": request.form.get('phone'),
            "age": request.form.get('age'),
            "gender": request.form.get('gender')
        }

        # check duplicate email
        if patients.find_one({"email": patient["email"]}):
            return "Patient email already exists."

        patients.insert_one(patient)

        return redirect('/admin/patients')

    return render_template("admin_add_patient.html")
# ================= DELETE PATIENT =================
@app.route('/admin/patient/<patient_id>/delete', methods=['POST'])
def admin_delete_patient(patient_id):

    if 'admin_id' not in session:
        return redirect('/admin/login')

    patients.delete_one({
        "_id": ObjectId(patient_id)
    })

    return redirect('/admin/patients')

# ================= ADMIN - VIEW ALL PREDICTIONS =================
@app.route('/admin/predictions')
def admin_predictions():

    if 'admin_id' not in session:
        return redirect('/admin/login')

    all_predictions = list(
        predictions.find().sort("prediction_date", -1)
    )

    for pred in all_predictions:

        # Patient information
        if 'patient_id' in pred:
            try:
                patient = patients.find_one(
                    {"_id": ObjectId(pred['patient_id'])}
                )

                pred['patient_name'] = (
                    patient['name']
                    if patient
                    else "Unknown"
                )

            except Exception:
                pred['patient_name'] = "Unknown"

        else:
            pred['patient_name'] = "Unknown"


        # Status fallback
        if 'status' not in pred:
            if pred.get('result') == 1:
                pred['status'] = "Diabetic"
            else:
                pred['status'] = "Non-Diabetic"


        # Date fallback
        if 'prediction_date' not in pred:
            pred['prediction_date'] = None


    return render_template(
        "admin_predictions.html",
        predictions=all_predictions
    )

# ================= ADMIN - VIEW ALL CONSULTATIONS =================
@app.route('/admin/consultations')
def admin_consultations():
    if 'admin_id' not in session:
        return redirect('/admin/login')
    
    all_consultations = list(consultations.find().sort("consultation_date", -1))
    
    for cons in all_consultations:
        patient = patients.find_one({"_id": ObjectId(cons['patient_id'])})
        doctor = doctors.find_one({"_id": ObjectId(cons['doctor_id'])})
        cons['patient_name'] = patient['name'] if patient else "Unknown"
        cons['doctor_name'] = doctor['name'] if doctor else "Unknown"
    
    return render_template("admin_consultations.html", consultations=all_consultations)

# ================= ADMIN - VIEW ALL APPOINTMENTS =================
# ================= ADMIN - VIEW ALL APPOINTMENTS =================
@app.route('/admin/appointments')
def admin_appointments():

    if 'admin_id' not in session:
        return redirect('/admin/login')

    search = request.args.get("search", "").strip().lower()
    status = request.args.get("status", "")

    all_appointments = list(
        appointments.find().sort("appointment_date", -1)
    )

    filtered = []

    for apt in all_appointments:

        # Patient
        patient = None
        try:
            patient = patients.find_one(
                {"_id": ObjectId(apt["patient_id"])}
            )
        except:
            pass

        apt["patient_name"] = (
            patient["name"] if patient else "Unknown"
        )

        # Doctor
        doctor = None
        try:
            doctor = doctors.find_one(
                {"_id": ObjectId(apt["doctor_id"])}
            )
        except:
            pass

        apt["doctor_name"] = (
            doctor["name"] if doctor else "Unknown"
        )

        patient_match = (
            search == "" or
            search in apt["patient_name"].lower()
        )

        status_match = (
            status == "" or
            apt.get("status") == status
        )

        if patient_match and status_match:
            filtered.append(apt)

    return render_template(
        "admin_appointments.html",
        appointments=filtered,
        search=search,
        status=status
    )
# ================= ADMIN - MANAGE NOTIFICATIONS =================

@app.route('/admin/notifications')
def admin_notifications():

    if 'admin_id' not in session:
        return redirect('/admin/login')


    all_notifications = list(
        notifications.find().sort(
            "created_at",
            -1
        )
    )


    for note in all_notifications:


        # Patient Name

        try:

            patient = patients.find_one(
                {
                    "_id": ObjectId(note["patient_id"])
                }
            )


            note["patient_name"] = (

                patient["name"]

                if patient

                else "Unknown"

            )


        except:

            note["patient_name"] = "Unknown"




        # Doctor Name

        try:

            doctor = doctors.find_one(
                {
                    "_id": ObjectId(note["doctor_id"])
                }
            )


            note["doctor_name"] = (

                doctor["name"]

                if doctor

                else "Unknown"

            )


        except:

            note["doctor_name"] = "Unknown"




    return render_template(
        "admin_notifications.html",
        notifications=all_notifications
    )




# ================= DELETE NOTIFICATION =================

@app.route('/admin/notification/delete/<notification_id>')
def delete_notification(notification_id):

    if 'admin_id' not in session:
        return redirect('/admin/login')


    notifications.delete_one(
        {
            "_id": ObjectId(notification_id)
        }
    )


    return redirect('/admin/notifications')

   # ================= ADMIN ANALYTICS =================
@app.route('/admin/analytics')
def admin_analytics():

    if 'admin_id' not in session:
        return redirect('/admin/login')


    total_patients = patients.count_documents({})
    total_doctors = doctors.count_documents({})
    total_predictions = predictions.count_documents({})
    total_appointments = appointments.count_documents({})


    diabetic_count = predictions.count_documents({
        "result": 1
    })

    normal_count = predictions.count_documents({
        "result": 0
    })


    prediction_labels = [
        "Diabetic",
        "Non-Diabetic"
    ]

    prediction_values = [
        diabetic_count,
        normal_count
    ]


    appointment_labels = [
        "Pending",
        "Approved",
        "Rejected"
    ]

    appointment_values = [
        appointments.count_documents({"status":"Pending"}),
        appointments.count_documents({"status":"Approved"}),
        appointments.count_documents({"status":"Rejected"})
    ]


    return render_template(
        "admin_analytics.html",

        total_patients=total_patients,
        total_doctors=total_doctors,
        total_predictions=total_predictions,
        total_appointments=total_appointments,

        prediction_labels=prediction_labels,
        prediction_values=prediction_values,

        appointment_labels=appointment_labels,
        appointment_values=appointment_values
    )
# ================= ADMIN HEALTH RECOMMENDATION MANAGEMENT =================

@app.route('/admin/health-recommendations')
def admin_health_recommendations():

    if 'admin_id' not in session:
        return redirect('/admin/login')


    all_recommendations = list(
    recommendations.find().sort(
        "updated",
        -1
    )
)


    for rec in all_recommendations:

        try:

            patient = patients.find_one(
                {
                    "_id": ObjectId(rec["patient_id"])
                }
            )

            if patient:
                rec["patient_name"] = patient.get(
                    "name",
                    "Unknown"
                )
            else:
                rec["patient_name"] = "Unknown"


        except:

            rec["patient_name"] = "Unknown"



    return render_template(
        "admin_health_recommendations.html",
        recommendations=all_recommendations
    )
# ================= ADMIN HEALTH RECOMMENDATIONS =================
# ================= ADMIN HEALTH RECOMMENDATIONS =================

@app.route('/admin/recommendations')
def admin_recommendations():

    if 'admin_id' not in session:
        return redirect('/admin/login')


    all_recommendations = list(
        recommendations.find().sort(
            "updated",
            -1
        )
    )


    # Add patient name
    for r in all_recommendations:

        patient = patients.find_one(
            {
                "_id": ObjectId(r["patient_id"])
            }
        )


        if patient:
            r["patient_name"] = patient.get(
                "name",
                "Unknown Patient"
            )
        else:
            r["patient_name"] = "Unknown Patient"



    all_patients = list(
        patients.find()
    )


    return render_template(
        "admin_recommendations.html",
        recommendations=all_recommendations,
        patients=all_patients
    )
# ================= ADD HEALTH RECOMMENDATION =================

@app.route('/admin/add-recommendation', methods=['POST'])
def add_recommendation():

    if 'admin_id' not in session:
        return redirect('/admin/login')


    patient_id = request.form.get("patient_id")
    diet = request.form.get("diet")
    exercise = request.form.get("exercise")
    tips = request.form.get("tips")


    if not patient_id:
        return "Patient not selected"


    recommendation_data = {

        "patient_id": str(patient_id),

        "diet": diet,

        "exercise": exercise,

        "tips": tips,

        "updated": datetime.now()

    }


    recommendations.insert_one(recommendation_data)


    return redirect('/admin/recommendations')
# ================= DELETE RECOMMENDATION =================

@app.route('/admin/delete-recommendation/<recommendation_id>')
def delete_recommendation(recommendation_id):

    if 'admin_id' not in session:
        return redirect('/admin/login')

    recommendations.delete_one(
        {
            "_id": ObjectId(recommendation_id)
        }
    )

    return redirect('/admin/recommendations')
# ================= EDIT RECOMMENDATION =================

@app.route('/admin/edit-recommendation/<recommendation_id>',
methods=['GET','POST'])
def edit_recommendation(recommendation_id):

    if 'admin_id' not in session:
        return redirect('/admin/login')

    recommendation = recommendations.find_one(
        {
            "_id": ObjectId(recommendation_id)
        }
    )

    if request.method == "POST":

        recommendations.update_one(

            {
                "_id": ObjectId(recommendation_id)
            },

            {
                "$set":{

                    "diet":request.form["diet"],

                    "exercise":request.form["exercise"],

                    "tips":request.form["tips"],

                    "updated":datetime.now()

                }
            }

        )

        return redirect('/admin/recommendations')

    return render_template(
        "edit_recommendation.html",
        recommendation=recommendation
    )
# ================= ADMIN - LOGOUT =================
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_email', None)
    return redirect('/admin/login')

# ================= RUN =================
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
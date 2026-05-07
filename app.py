from flask import *
import pymysql
import os
from flask_cors import CORS
# CORS => CROSS ORIGIN RESOURCE SHARING

# initialize flask

app=Flask(__name__)
CORS(app)

if not os.path.exists("static/images"):
    os.makedirs("static/images")
app.config["UPLOAD_FOLDER"]="static/images"
@app.route("/api/signup",methods=["POST"])
def signup():
    # request user input
    username=request.form["username"]
    email=request.form["email"]
    password=request.form["password"]
    phone=request.form["phone"]


    connection=pymysql.connect(host="mysql-leshan.alwaysdata.net",user="leshan",password="modcom1234",database="leshan_sokogarden")
                                                    
    
    cursor=connection.cursor()

    
    sql="insert into users(username,email,password,phone)values(%s,%s,%s,%s)"


    data=(username,email,password,phone)

    cursor.execute(sql,data)

  
    connection.commit()

    
    return jsonify({"Message":"Thank you for joining"})
    
# signin api
# signin route/end point
@app.route("/api/signin",methods=["POST"])
def signin():
  
    email=request.form["email"]
    password=request.form["password"]

    connection=pymysql.connect(host="mysql-leshan.alwaysdata.net",user="leshan",password="modcom1234",database="leshan_sokogarden")

    cursor=connection.cursor(pymysql.cursors.DictCursor)

    
    sql="select * from users where email=%s and password=%s"

   
    data=(email,password)

    cursor.execute(sql,data)

  
    if cursor.rowcount==0:
        return jsonify({"Message":"Login failed"})  
    else:
        user=cursor.fetchone()
        user.pop("password",None)
        return jsonify({"Message":"Login success","user":user})
    
# add product api
@app.route("/api/add_product",methods=["POST"])

def add_product():
    doctor_name=request.form["doctor_name"]
    doctor_description=request.form["doctor_description"]
    doctor_location=request.form["doctor_location"]
    appointment_cost=request.form["appointment_cost"]
    doctor_photo=request.files["doctor_photo"]

  
    filename=doctor_photo.filename

    photo_path=os.path.join(app.config["UPLOAD_FOLDER"],filename)

    doctor_photo.save(photo_path)

    connection=pymysql.connect(host="mysql-leshan.alwaysdata.net",user="leshan",password="modcom1234",database="leshan_sokogarden")

    cursor=connection.cursor()

  
    sql="insert into product_details(doctor_name,doctor_description,doctor_location,appointment_cost,doctor_photo)values(%s,%s,%s,%s,%s)"

   
    data=(doctor_name,doctor_description,doctor_location,appointment_cost,filename)

    cursor.execute(sql,data)

    connection.commit()

    return jsonify({"Messsage":"Doctor added successfully"})

# create the app route
@app.route("/api/get_product")

def get_product():
  
    connection=pymysql.connect(host="mysql-leshan.alwaysdata.net",user="leshan",password="modcom1234",database="leshan_sokogarden")
    
    cursor=connection.cursor(pymysql.cursors.DictCursor)

    
    sql="select * from product_details"

   
    cursor.execute(sql)

   
    doctor=cursor.fetchall()

    return jsonify(doctor)

# book appointment api
@app.route("/api/book_appointment",methods=["POST"])

def book_appointment():

    # request user input
    user_id=request.form["user_id"]
    doctor_id=request.form["doctor_id"]
    appointment_date=request.form["appointment_date"]
    appointment_time=request.form["appointment_time"]

    #create connection
    connection=pymysql.connect(host="mysql-leshan.alwaysdata.net",user="leshan",password="modcom1234",database="leshan_sokogarden")

    #create a cursor
    cursor=connection.cursor()

    #check if slot is already booked
    check_sql="""
    SELECT * FROM appointments
    WHERE doctor_id=%s
    AND appointment_data=%s
    AND appointment_time=%s
    """

    check_data=(
        doctor_id,
        appointment_date,
        appointment_time
    )

    cursor.execute(check_sql,check_data)

    #if slot exists
    if cursor.rowcount > 0:
        return jsonify({
            "Message":"Appointment slot already booked"
        })
    
    #insert appointment
    sql="""
    INSERT INTO appointments
    (user_id,doctor_id,appointment_date,appointment_time,status)

    VALUES(%s,%s,%s,%s,%s)
    """

    data=(
        user_id,
        doctor_id,
        appointment_date,
        appointment_time,
        "Pending"
    )

    cursor.execute(sql,data)

    # save 
    connection.commit()

    return jsonify({
        "Message":"Appointment booked successfully"
    })


# gat appointments api
@app.route("/api/get_appointments")

def get_appointments():

    #get user id
    user_id=request.args.get("patient_id")

    #create connection
    connection=pymysql.connect(host="localhost",user="root",password="",database="tembo_sokogarden_shawn")

    #dictionary cursor
    cursor=connection.cursor(pymysql.cursors.DictCursor)

    #sql statement
    sql="""
    SELECT
    appointments.appointment_id,
    appointments.appointment_date,
    appointments.appointment_time,
    appointments.status,

    doctors.doctor_name,
    doctors.description

    FROM appointments

    JOIN doctors
    ON appointments.doctor_id=doctors.id
    WHERE appointments.user_id=%s
    """

    data=(user_id)

    # execute
    cursor.execute(sql,data)

    # fetch 
    appointments=cursor.fetchall()

    # fetch
    return jsonify(appointments)

# cancel appointment api
@app.route("/api/cancel_appointments",methods=["POST"])

def cancel_appointments():

    # request appointment_id
    appointment_id=request.form["appointment_id"]

    # create connection
    connection=pymysql.connect(host="localhost",user="root",password="",database="tembo_sokogarden_shawn")

    # create cursor 
    cursor=connection.cursor()

    # sql 
    sql="DELETE FROM appointments WHERE appointments_id=%s"

    data=(appointment_id)

    # execute
    cursor.execute(sql,data)

    # save
    connection.commit()

    return jsonify ({
        "Message":"Appointment caancelled successfully"
    })



# Mpesa Payment Route/Endpoint 
import requests

import datetime
import base64
from requests.auth import HTTPBasicAuth

@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"

        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))

        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']

        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')

        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,  # use 1 when testing
            "PartyA": phone ,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }

        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }

        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL

        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone"})




























# app.run(debug=True)



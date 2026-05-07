from flask import * 

# initialize the flask app
app=Flask(__name__)

# define the route
@app.route("/api/home")
def home():
    return jsonify({"Message":"Welcome to home api"})

# create a route for products
@app.route("/api/product")
def product():
    return jsonify({"Message":"Welcome to product api"})

# create a route named services
@app.route("/api/services")
def services():
    return jsonify({"Message":"Welcome to our services api"})

# creating a route to accept user input 
@app.route("/api/calc",methods=["POST"])
def calc():
    num1=request.form["num1"]
    num2=request.form["num2"]

    SUM=int(num1)+int(num2)

    return jsonify({"Answer":SUM})

@app.route("/api/multiply",methods=["POST"])
def multiply():
    num1=request.form["num1"]
    num2=request.form["num2"]

    multiply=int(num1)*int(num2)

    return jsonify({"Answer":multiply})
    


# run
app.run(debug=True)

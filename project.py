# Import Flask Library
# render_template sends back html files from templates folder
from flask import Flask, render_template, request, session, url_for, redirect
import pymysql.cursors

# Initialize the app from Flask
app = Flask(__name__)

# Configure MySQL
conn = pymysql.connect(host='localhost',
                       user='root',
                       password='',
                       db='AirTicketSystem',
                       charset='utf8mb4',
                       port= 3306, # MAKE SURE TO CHANGE PORT
                       cursorclass=pymysql.cursors.DictCursor)

# Homepage/Root level
@app.route('/')
def homepage():
    return render_template('homepage.html')

@app.route('/search_public', methods=['GET', 'POST'])
def search_public():
    if request.method == 'POST':

        print(request.form)

        departure_airport = request.form["departure_airport"]
        arrival_airport = request.form["arrival_airport"]
        departure_date = request.form["departure_date"]
        cursor = conn.cursor()

        print(departure_airport, arrival_airport, departure_date)

        if not departure_airport or not arrival_airport or not departure_date:
            return render_template('search_public.html', error='Please fill in all fields.')

        # Example: Perform a database query based on form data
        cursor = conn.cursor()
        query = "SELECT * FROM Flight WHERE departure_airport = %s AND arrival_airport = %s AND departure_date >= %s"
        cursor.execute(query, (departure_airport, arrival_airport, departure_date))
        display_flights = cursor.fetchall()

        # Redirect to search_public_results page
        return redirect(url_for('search_public_results', results=display_flights))

    return render_template('search_public.html')

@app.route('/search_public_results', methods=['GET', 'POST'])
def search_public_results():
    try:
        # Retrieve form data from the query string (GET request)
        departure_airport = request.args.get("departure_airport")
        arrival_airport = request.args.get("arrival_airport")
        departure_date = request.args.get("departure_date")

        # Perform any actions needed for displaying results
        # Example: Retrieve search results from the database
        cursor = conn.cursor()
        query = "SELECT * FROM Flight WHERE departure_airport = %s AND arrival_airport = %s AND departure_date = %s"
        cursor.execute(query, (departure_airport, arrival_airport, departure_date))
        search_results = cursor.fetchall()

        # Debugging statements
        print("Search Results:", search_results)
        print("Type of Search Results:", type(search_results))


        # Render the search_public_results.html template with the search results
        return render_template('search_public_results.html', flights=search_results)

    except Exception as e:
        # Print the exception for debugging
        print("Error:", e)
        return "An error occurred."

# Define route for CUSTOMER login
@app.route('/customer_login')
def customer_login():
    return render_template('customer_login.html')

# Define route for STAFF login
@app.route('/staff_login')
def staff_login():
    return render_template('staff_login.html')

# Define route for CUSTOMER register
@app.route('/customer_register')
def customer_register():
    return render_template('customer_register.html')

# Define route for STAFF register
@app.route('/staff_register')
def staff_register():
    return render_template('staff_register.html')

# Authenticates CUSTOMER login
@app.route('/customer_login_auth', methods=['GET', 'POST'])
def customer_login_auth():
    # grabs information from the forms
    email = request.form['email']
    password = request.form['password']
    cursor = conn.cursor()

    # executes query
    query = 'SELECT * FROM Customer WHERE customer_email = %s and password = %s'
    cursor.execute(query, (email, password))

    # stores the results in a variable
    data = cursor.fetchone() # retrieves the first row from result set produced by the query as dictionary or None for no matching rows
    cursor.close()
    error = None
    if(data):
        # creates a session for the user
        # session is a built in
        session['email'] = email
        return redirect(url_for('customer_home'))
    else:
        # returns an error message to the html page
        error = 'Invalid customer login.'
        return render_template('customer_login.html', error=error)

# Authenticates STAFF login
@app.route('/staff_login_auth', methods=['GET', 'POST'])
def staff_login_auth():
    username = request.form['username']
    password = request.form['password']
    cursor = conn.cursor()

    query = 'SELECT * FROM Airline_Staff WHERE staff_username = %s and staff_password = %s'
    cursor.execute(query, (username, password))

    data = cursor.fetchone()
    cursor.close()
    error = None
    if(data):
        session['username'] = username
        return redirect(url_for('staff_home'))
    else:
        error = 'Invalid staff login.'
        return render_template('staff_login.html', error=error)

#Authenticates CUSTOMER register
@app.route('/customer_register_auth', methods=['GET', 'POST'])
def customer_register_auth():
    # grabs information from the forms
    email = request.form['email']
    password = request.form['password'] # HASH PASSWORD
    first_name = request.form['first name']
    last_name = request.form['last name']
    building_num = request.form['building number']
    street = request.form['street name']
    apt = request.form['apartment number']
    city = request.form['city']
    state = request.form['state']
    zip_code = request.form['zip code']
    phone = request.form['phone number'] # Can have more than one phone number
    passport_num = request.form['passport number']
    passport_exp = request.form['passport expiration']
    passport_country = request.form['passport country']
    date_of_birth = request.form['date of birth']
    cursor = conn.cursor()

    # executes query
    query = 'SELECT * FROM Customer WHERE customer_email = %s'
    cursor.execute(query, (email))

    # stores the results in a variable
    data = cursor.fetchone()
    error = None

    if(data):
        #If the previous query returns data, then user exists
        error = "This customer user already exists."
        return render_template('customer_register.html', error=error)
    else:
        customer_query = 'INSERT INTO Customer VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'
        cursor.execute(customer_query, (email, first_name, last_name, password,
                             building_num, street, apt, city, state, zip_code,
                             passport_num, passport_exp, passport_country, date_of_birth))

        customer_contact_query = 'INSERT INTO Customer_contact VALUES(%s, %s)'
        cursor.execute(customer_contact_query, (email, phone))
        conn.commit()
        cursor.close()
        return render_template('homepage.html')

#Authenticates STAFF register
@app.route('/staff_register_auth', methods=['GET', 'POST'])
def staff_register_auth():
    # grabs information from the forms
    username = request.form['username']
    airline_name = None # Not in register form
    password = request.form['password'] # HASH PASSWORD
    first_name = request.form['first name']
    last_name = request.form['last name']
    date_of_birth = request.form['date of birth']
    phone = request.form['phone number']
    email = request.form['email']
    cursor = conn.cursor()

    # executes query
    query = 'SELECT * FROM Airline_Staff WHERE  staff_username= %s'
    cursor.execute(query, (username))

    # stores the results in a variable
    data = cursor.fetchone()
    error = None

    if(data):
        #If the previous query returns data, then user exists
        error = "This airline staff user already exists."
        return render_template('staff_register.html', error=error)
    else:
        staff_query = '''INSERT INTO Airline_Staff (
                         staff_username, airline_name, staff_password, staff_firstname, staff_lastname, staff_dob) 
                         VALUES (%s, %s, %s, %s, %s, %s)
                      '''
        cursor.execute(staff_query, (username, airline_name, password, first_name, last_name, date_of_birth))

        customer_phone_query = 'INSERT INTO Airline_Staff_Phone VALUES(%s, %s)'
        cursor.execute(customer_phone_query, (username, phone))

        customer_email_query = 'INSERT INTO Airline_Staff_Email VALUES(%s, %s)'
        cursor.execute(customer_email_query, (username, email))

        conn.commit()
        cursor.close()
        return render_template('homepage.html')

# Currently displays "Welcome Customer first_name last_name"
@app.route('/customer_home')
def customer_home():
    if ('email' in session):  # Check if 'email' is stored in the session
        email = session['email']

        # Retrieve customer's first name and last name from database
        cursor = conn.cursor()
        query = 'SELECT first_name, last_name FROM Customer WHERE customer_email = %s'
        cursor.execute(query, (email))

        customer_data = cursor.fetchone()
        cursor.close()
        first_name = customer_data['first_name']
        last_name = customer_data['last_name']

    # Pass first name and last name to the template
    return render_template('customer_home.html', first_name=first_name, last_name=last_name)

# Currently displays "Welcome Airline Staff first_name last_name"
@app.route('/staff_home')
def staff_home():
    if ('username' in session):
        username = session['username']

        cursor = conn.cursor()
        query = 'SELECT staff_firstname, staff_lastname FROM Airline_Staff WHERE staff_username = %s'
        cursor.execute(query, (username))

        staff_data = cursor.fetchone()
        cursor.close()
        first_name = staff_data['staff_firstname']
        last_name = staff_data['staff_lastname']

    return render_template('staff_home.html', first_name=first_name, last_name=last_name)

#Define route for additional CUSTOMER phone
# @app.route('/add_customer_phone', methods=['GET', 'POST'])
# def add_customer_phone():
#     email = session['email']
#     phone = request.form['phone number']
#     cursor = conn.cursor()
#
#     customer_contact_query = 'INSERT INTO Customer_contact VALUES(%s, %s)'
#     cursor.execute(customer_contact_query, (email, phone))
#
#     return render_template('customer_home.html')

# Define route for additional STAFF phone
# Can also have more than 1 email
# @app.route('/add_staff_phone')
# def add_staff_phone():
#     email = request.form['email']
#     phone = request.form['phone number']
#     cursor = conn.cursor()
#
#     customer_contact_query = 'INSERT INTO Customer_contact VALUES(%s, %s)'
#     cursor.execute(customer_contact_query, (email, phone))
#
#     return render_template('customer_home.html')

@app.route('/staff_logout')
def staff_logout():
    session.pop('username')
    return redirect('/')

@app.route('/customer_logout')
def customer_logout():
    session.pop('email')
    return redirect('/')

app.secret_key = 'CS3083'
#Run the app on localhost port 8889
#debug = True -> you don't have to restart flask
#for changes to go through, TURN OFF FOR PRODUCTION
if __name__ == "__main__":
    app.run('127.0.0.1', port = 5000, debug = True)
# MAKE SURE TO CHANGE PORT
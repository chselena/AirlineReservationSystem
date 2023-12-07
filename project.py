# Import Flask Library
# render_template sends back html files from templates folder
from flask import Flask, render_template, request, session, url_for, redirect
import pymysql.cursors

# Initialize the app from Flask
app = Flask(__name__)

# Configure MySQL
conn = pymysql.connect(host='localhost',
                       user='root',
                       password='root',
                       db='AirTicketSystem',
                       charset='utf8mb4',
                       port= 8889, # MAKE SURE TO CHANGE PORT
                       cursorclass=pymysql.cursors.DictCursor)

# Homepage/Root level
@app.route('/')
def homepage():
    return render_template('homepage.html')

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
    airline_name = request.form['airline name'] # Not in register form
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
        cursor1 = conn.cursor()
        name_query = 'SELECT first_name, last_name FROM Customer WHERE customer_email = %s'
        cursor1.execute(name_query, (email))

        customer_data = cursor1.fetchone()
        cursor1.close()
        first_name = customer_data['first_name']
        last_name = customer_data['last_name']

        # Customer case 1 (Selena's code starts here)
        cursor2 = conn.cursor()
        query = '''SELECT flight_num, departure_date, departure_time, airline_name, airplane_id, rate, comment 
                       FROM Had 
                       WHERE departure_date < CURRENT_DATE() OR (departure_date = CURRENT_DATE() AND departure_time < CURRENT_TIME()) AND customer_email = %s ORDER BY departure_date
                '''
        cursor2.execute(query, (email))
        data1 = cursor2.fetchall()
        if (data1): # shows previous flights
            for each in data1:
                print(each['flight_num'], each['departure_date'], each['departure_time'], each['airline_name'],
                      each['airplane_id'], each['rate'], each['comment'])
            cursor2.close()
            # Pass first name and last name to the template
            return render_template('customer_home.html', first_name=first_name, last_name=last_name, flights=data1)
        else: #if no previous flights, shows the future flights list
            cursor3 = conn.cursor()
            query = '''SELECT * 
                        FROM Flight 
                        WHERE departure_date > CURRENT_DATE() OR (departure_date = CURRENT_DATE() AND departure_time > CURRENT_TIME()) ORDER BY departure_date'''
            cursor3.execute(query)
            data2 = cursor3.fetchall()
            for each in data2:
                print(each['flight_num'], each['departure_date'], each['departure_time'], each['airline_name'],
                      each['airplane_id'])
            cursor3.close()
            return render_template('customer_home.html', first_name=first_name, last_name=last_name, future_flights=data2)


@app.route('/rate_comment')
def rate_comment():
    if ('email' in session):  # Check if 'email' is stored in the session

        cursor2 = conn.cursor()
        flight_num = request.form['flight_num']
        airline = request.form['airline_name']
        rate = request.form['rate']
        comment = request.form['comment']

        rate_comment_query = '''UPDATE Had 
            SET rate = %s, comment = %s
            WHERE flight_num = %s AND airline_name = %s
            '''
        cursor2.execute(rate_comment_query, (rate, comment, flight_num, airline))
        conn.commit()
        cursor2.close()
        return redirect(url_for('customer_home'))


# Currently displays "Welcome Airline Staff: first_name last_name"
@app.route('/staff_home', methods=['GET', 'POST'])
def staff_home():
    username = session['username']

    cursor = conn.cursor()
    query = 'SELECT staff_firstname, staff_lastname, airline_name FROM Airline_Staff WHERE staff_username = %s'
    cursor.execute(query, (username))

    staff_data = cursor.fetchone()
    cursor.close()
    first_name = staff_data['staff_firstname']
    last_name = staff_data['staff_lastname']
    airline_name = staff_data['airline_name']

    #default show future flights within 30 days BTW CAN WE USE INTERVAL 30 DAY???????!!!!!!
    cursor2 = conn.cursor()
    query = '''SELECT *
                FROM Flight
                WHERE airline_name = %s
                AND (
                    (departure_date > CURRENT_DATE() AND departure_date <= DATE_ADD(CURRENT_DATE(), INTERVAL 30 DAY))
                    OR (departure_date = CURRENT_DATE() AND departure_time >= CURRENT_TIME())
                )
                ORDER BY departure_date, departure_time; '''
    cursor2.execute(query, (airline_name))
    data = cursor2.fetchall()
    for each in data:
        print(each['flight_num'], each['departure_date'], each['departure_time'], each['airline_name'],
        each['airplane_id'])
    cursor2.close()
    return render_template('staff_home.html', first_name=first_name, last_name=last_name, airline_name=airline_name, future_flights=data)

@app.route('/flight_inrange', methods=['GET', 'POST'])
def flight_inrange():
    if ('username' in session): 
        username = session['username']
        cursor = conn.cursor()
        query = 'SELECT staff_firstname, staff_lastname, airline_name FROM Airline_Staff WHERE staff_username = %s'
        cursor.execute(query, (username))

        staff_data = cursor.fetchone()
        cursor.close()
        first_name = staff_data['staff_firstname']
        last_name = staff_data['staff_lastname']
        airline_name = staff_data['airline_name']

        if request.method == 'POST':
            cursor3 = conn.cursor()
            departure_airport = request.form["departure_airport"]
            arrival_airport = request.form["arrival_airport"]
            departure_date = request.form["departure_date"]
            arrival_date = request.form["arrival_date"]
            
            search_query = ''' SELECT *
                    FROM Flight
                    WHERE airline_name = %s AND departure_airport = %s AND arrival_airport = %s
                    AND (departure_date >= %s AND arrival_date <= %s)
                    ORDER BY departure_date, departure_time'''
            cursor3.execute(search_query, (airline_name, departure_airport, arrival_airport, departure_date, arrival_date))
            flights = cursor3.fetchall()
            cursor3.close
            return render_template('staff_home.html', first_name=first_name, last_name=last_name, airline_name=airline_name, future_flights=flights)

#view customers of a flight
@app.route('/view_customers', methods=['GET', 'POST'])
def view_customers():
    print('i am in view customers method')
    if ('username' in session): 
        flight_num = request.form.get('flight_num')
        departure_date = request.form.get('departure_date')
        departure_time = request.form.get('departure_time')
        airline_name = request.form.get('airline_name')
        airplane_id = request.form.get('airplane_id')
        print("Form Data:", flight_num, departure_date, departure_time, airline_name, airplane_id)

        # Query to retrieve customers for a specific flight
        query = '''
            SELECT C.customer_email, C.first_name, C.last_name
            FROM Purchase P JOIN Ticket T 
            ON P.ticket_id = T.ticket_id JOIN Flight F 
            ON T.flight_num = F.flight_num AND T.departure_date = F.departure_date AND T.departure_time = F.departure_time AND T.airline_name = F.airline_name AND T.airplane_id = F.airplane_id JOIN Customer C 
            ON P.customer_email = C.customer_email 
            WHERE F.flight_num = %s AND F.departure_date = %s AND F.departure_time = %s AND F.airline_name = %s AND F.airplane_id = %s
        '''
        with conn.cursor() as cursor:
            cursor.execute(query, (flight_num, departure_date, departure_time, airline_name, airplane_id))
            customers = cursor.fetchall()
        cursor.close()
        if (customers):
            for each in customers:
                print('hiiiii im hereeeeeeee')
                print(each['customer_email'], each['first_name'], each['last_name'])
        return render_template('view_customers.html', list_customers=customers, flight_num=flight_num) 

# Adds additional CUSTOMER phone
@app.route('/add_customer_phone', methods=['POST'])
def add_customer_phone():
    email = session['email']
    phone = request.form['phone_number']
    cursor = conn.cursor()

    query = 'INSERT INTO Customer_contact VALUES(%s, %s)'
    cursor.execute(query, (email, phone))

    conn.commit()
    cursor.close()

    return redirect(url_for('customer_home'))

# Adds additional STAFF phone
@app.route('/add_staff_phone', methods=['POST'])
def add_staff_phone():
    username = session['username']
    phone = request.form['phone_number']
    cursor = conn.cursor()

    query = 'INSERT INTO Airline_Staff_Phone VALUES(%s, %s)'
    cursor.execute(query, (username, phone))

    conn.commit()
    cursor.close()

    return redirect(url_for('staff_home'))

# Adds additional STAFF phone
@app.route('/add_staff_email', methods=['POST'])
def add_staff_email():
    username = session['username']
    email = request.form['email']
    cursor = conn.cursor()

    query = 'INSERT INTO Airline_Staff_Email VALUES(%s, %s)'
    cursor.execute(query, (username, email))

    conn.commit()
    cursor.close()

    return redirect(url_for('staff_home'))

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
    app.run('127.0.0.1', port = 8889, debug = True)
# MAKE SURE TO CHANGE PORT
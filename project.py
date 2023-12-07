# Import Flask Library
# render_template sends back html files from templates folder
from flask import Flask, render_template, request, session, url_for, redirect
from datetime import date
from dateutil.relativedelta import relativedelta #pip install python-dateutil
import pymysql.cursors
import datetime
from functools import wraps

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

# This is a decorator that will make the route only accessible to logged in users
def customer_protected_route(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if 'email' in session:
            # let the user see the protected page
            return route(*args, **kwargs)
        else:
            # otherwise redirect to unauthorized
            return render_template('unauthorized.html')
    return wrapper

def staff_protected_route(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if 'username' in session:
            # let the user see the protected page
            return route(*args, **kwargs)
        else:
            # otherwise redirect to unauthorized
            return render_template('unauthorized.html')
    return wrapper

@app.route('/search', methods=['GET', 'POST'])
def search():
    if request.method == 'POST':
        departure_airport = request.form["departure_airport"]
        arrival_airport = request.form["arrival_airport"]
        departure_date = request.form["departure_date"]

        if request.form.get("search_one_way"):
            with conn.cursor() as cursor:
                query = "SELECT * FROM Flight WHERE departure_airport = %s AND arrival_airport = %s AND departure_date >= %s"
                cursor.execute(query, (departure_airport, arrival_airport, departure_date))
                flights = cursor.fetchall()

            return render_template('search.html', flights={"departure": flights, "return": []})

        elif request.form.get("search_round_trip"):
            with conn.cursor() as cursor:
                return_date = request.form.get("return_date")

                # Fetch flights for the departure leg
                departure_query = "SELECT * FROM Flight WHERE departure_airport = %s AND arrival_airport = %s AND departure_date >= %s"
                cursor.execute(departure_query, (departure_airport, arrival_airport, departure_date))
                departure_flights = cursor.fetchall()

                # Fetch flights for the return leg
                return_query = "SELECT * FROM Flight WHERE departure_airport = %s AND arrival_airport = %s AND departure_date >= %s"
                if return_date > departure_date:
                    cursor.execute(return_query, (arrival_airport, departure_airport, return_date))
                    return_flights = cursor.fetchall()
                else:
                    return render_template('search.html', error='Please select a Return Date after the Departure Date')

            # Combine both sets of flights for rendering
            flights = {"departure": departure_flights, "return": return_flights}

            return render_template('search.html', flights=flights)
        
    return render_template('search.html', error=None)

@app.route('/customer_purchase_ticket', methods=['GET', 'POST'])
@customer_protected_route
def customer_purchase_ticket():
    selected_ticket_id = request.form.get('selected_ticket_id')
    flight_num = request.form.get('flight_num')
    airline_name = request.form.get('airline_name')
    departure_date = request.form.get('departure_date')
    departure_time = request.form.get('departure_time')
    airplane_id = request.form.get('airplane_id')

    print("Selected Ticket ID:", selected_ticket_id)
    print("Flight Number:", flight_num)
    print("Airline Name:", airline_name)
    print("Departure Date:", departure_date)
    print("Departure Time:", departure_time)

    show_tickets_query = """ 
                        SELECT * 
                        FROM Ticket as t NATURAL JOIN Flight 
                        WHERE t.flight_num = %s 
                        AND t.airline_name = %s
                        AND t.departure_date = %s
                        AND t.departure_time = %s
                        AND t.airplane_id = %s          
                        """
    
    with conn.cursor() as cursor:
        cursor.execute(show_tickets_query, (flight_num, airline_name, departure_date, departure_time, airplane_id))
        tickets = cursor.fetchall()

    return render_template('customer_purchase_ticket.html', tickets=tickets)


# Define route for CUSTOMER login
@app.route('/customer_login')
def customer_login():
    session['customer_logged_in'] = True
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
@customer_protected_route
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


@app.route('/rate_comment', methods=['GET', 'POST'])
@customer_protected_route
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


# Currently displays "Welcome Airline Staff first_name last_name"
@app.route('/staff_home')
@staff_protected_route
def staff_home():
    username = session['username']

    cursor = conn.cursor()
    query = 'SELECT staff_firstname, staff_lastname FROM Airline_Staff WHERE staff_username = %s'
    cursor.execute(query, (username))

    staff_data = cursor.fetchone()
    cursor.close()
    first_name = staff_data['staff_firstname']
    last_name = staff_data['staff_lastname']

    return render_template('staff_home.html', first_name=first_name, last_name=last_name)

@app.route('/track_spending_page')
@customer_protected_route
def track_spending_page():
    email = session['email']

    cursor1 = conn.cursor()

    query = '''SELECT sum(ticket_sold_price) FROM Purchase 
                   WHERE customer_email = %s AND YEAR(purchase_date) = YEAR(CURDATE());'''
    cursor1.execute(query, (email))
    money_spent_curr_year = cursor1.fetchone()
    cursor1.close()

    cursor2=conn.cursor()
    # Calculate date range for the last 6 months
    end_date = date.today()
    start_date = end_date - relativedelta(months=6)

    query_last_6_months = '''SELECT MONTH(purchase_date), YEAR(purchase_date), SUM(ticket_sold_price) 
                                 FROM Purchase 
                                 WHERE customer_email = %s AND purchase_date BETWEEN %s AND %s 
                                 GROUP BY YEAR(purchase_date), MONTH(purchase_date);'''
    cursor2.execute(query_last_6_months, (email, start_date, end_date))
    spending_last_6_months = cursor2.fetchall()
    cursor2.close()

    return render_template('spending.html', money_spent_curr_year=money_spent_curr_year,
                           spending_last_6_months=spending_last_6_months)

@app.route('/custom_date_range_spending', methods=['GET'])
@customer_protected_route
def custom_date_range_spending():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    cursor = conn.cursor()
    query_total_spent = '''SELECT SUM(ticket_sold_price) FROM Purchase 
                           WHERE customer_email = %s AND purchase_date BETWEEN %s AND %s;'''
    cursor.execute(query_total_spent, (session['email'], start_date, end_date))
    total_spent_custom_range = cursor.fetchone()

    query_monthly_spending = '''SELECT MONTH(purchase_date), YEAR(purchase_date), SUM(ticket_sold_price) 
                                   FROM Purchase WHERE customer_email = %s 
                                   AND purchase_date BETWEEN %s AND %s 
                                   GROUP BY YEAR(purchase_date), MONTH(purchase_date);'''
    cursor.execute(query_monthly_spending, (session['email'], start_date, end_date))
    monthly_spending_custom_range = cursor.fetchall()

    cursor.close()

    return render_template('custom_date_range_spending.html', start_date=start_date, end_date=end_date,
                           total_spent_custom_range=total_spent_custom_range,
                           monthly_spending_custom_range=monthly_spending_custom_range)


# Adds additional CUSTOMER phone
@app.route('/add_customer_phone', methods=['POST'])
@customer_protected_route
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
@staff_protected_route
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
@staff_protected_route
def add_staff_email():
    username = session['username']
    email = request.form['email']
    cursor = conn.cursor()

    query = 'INSERT INTO Airline_Staff_Email VALUES(%s, %s)'
    cursor.execute(query, (username, email))

    conn.commit()
    cursor.close()

    return redirect(url_for('staff_home'))


# @app.route('/search')
# def select_flight():
#     return render_template('select_flight.html', flights=flights)

# @app.route('/purchase_ticket', methods=['POST'])
# def customer_purchase():
#     if request.method == 'POST':
#         # Get the selected ticket_id from the form
#         selected_ticket_id = request.form.get('ticket_id')

#         # Filter tickets based on the selected ticket_id
#         selected_tickets = [ticket for ticket in tickets if ticket['ticket_id'] == selected_ticket_id]

#         return render_template('customer_purchase.html', tickets=selected_tickets)

#     return redirect(url_for('select_flight'))

# @app.route('/search', methods=['POST'])
# def customer_purchase():
#     if 'email' not in session:
#         return redirect(url_for('customer_login'))
    
#     if request.method == 'POST':

#         ticket_id = request.form.get('ticket_id')
#         ticket_price = float(request.form.get('ticket_sold_price'))
#         flight_num = request.form.get('flight_num')

#         purchase_date = datetime.date.today()
#         purchase_time = datetime.datetime.now().time()

#         for flight in flights:
#             if flight['ticket_id'] == ticket_id:
#                 flight['status'] = 'sold'

#         return render_template('purchase_success.html', purchase_data=purchase_data)

#     return redirect(url_for('search'))

# def customer_purchase():
#     if 'email' not in session:
#         return redirect(url_for('customer_login'))

#     if request.method == 'POST':
#         selected_one_way = request.form.get('selected_one_way')
#         selected_return = request.form.get('selected_return')

#         if selected_one_way and not selected_return:
#             # Process one-way ticket purchase
#             ticket_id = selected_one_way
#             ticket_price = get_ticket_price(ticket_id)  # You need to implement this function
#             flight_num = get_flight_num(ticket_id)  # You need to implement this function
#             purchase_date = datetime.date.today()
#             purchase_time = datetime.datetime.now().time()

#             # Update the status or perform any other necessary actions
#             update_ticket_status(ticket_id)  # You need to implement this function

#             purchase_data = {
#                 'ticket_id': ticket_id,
#                 'ticket_price': ticket_price,
#                 'flight_num': flight_num,
#                 'purchase_date': purchase_date,
#                 'purchase_time': purchase_time
#             }

#             return render_template('purchase_success.html', purchase_data=purchase_data)
        
#         elif selected_return and not selected_one_way:
#             # Process return ticket purchase
#             ticket_id = selected_return
#             ticket_price = get_ticket_price(ticket_id)  # You need to implement this function
#             flight_num = get_flight_num(ticket_id)  # You need to implement this function
#             purchase_date = datetime.date.today()
#             purchase_time = datetime.datetime.now().time()

#             # Update the status or perform any other necessary actions
#             update_ticket_status(ticket_id)  # You need to implement this function

#             purchase_data = {
#                 'ticket_id': ticket_id,
#                 'ticket_price': ticket_price,
#                 'flight_num': flight_num,
#                 'purchase_date': purchase_date,
#                 'purchase_time': purchase_time
#             }

#             return render_template('purchase_success.html', purchase_data=purchase_data)
        
#         # Redirect to search if no ticket is selected
#         return redirect(url_for('search'))

#     # Redirect to search if not a POST request
#     return redirect(url_for('search'))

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
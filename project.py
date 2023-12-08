# Import Flask Library
# render_template sends back html files from templates folder
from flask import Flask, render_template, request, session, url_for, redirect
from datetime import date
from dateutil.relativedelta import relativedelta #pip install python-dateutil
import pymysql.cursors
from datetime import datetime
from functools import wraps
from decimal import Decimal


# Initialize the app from Flask
app = Flask(__name__)

# Configure MySQL
conn = pymysql.connect(host='localhost',
                       user='root',
                       password='', # MAKE SURE TO CHANGE PASSWORD
                       db='AirTicketSystem',
                       charset='utf8mb4',
                       port= 3306, # MAKE SURE TO CHANGE PORT
                       cursorclass=pymysql.cursors.DictCursor)

# Homepage/Root level
@app.route('/')
def homepage():
    conn.ping()
    return render_template('homepage.html')

# This is a decorator that will make the route only accessible to logged in customers
def customer_protected_route(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if session.get('email'):
            # let the user see the protected page
            return route(*args, **kwargs)
        else:
            # otherwise redirect to unauthorized
            return render_template('unauthorized.html')
    return wrapper

# This is a decorator that will make the route only accessible to logged in staff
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

'''
Search for flights function based on user input for departure airport, arrival airport, and departure date.
If user wants to see return flighs, they must enter a return date too.
Will display the results based on which button is pressed.
'''
@app.route('/search', methods=['GET', 'POST'])
def search():
    conn.ping()
    if request.method == 'POST':
        departure_airport = request.form["departure_airport"]
        arrival_airport = request.form["arrival_airport"]
        departure_date = request.form["departure_date"]

        departure_date_check = datetime.strptime(departure_date, '%Y-%m-%d').date()
        current_date = datetime.now().date()

        if departure_date_check < current_date:
            return redirect(url_for('search'))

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
                departure_query = """
                            SELECT *
                            FROM Flight
                            WHERE departure_airport = %s 
                                AND arrival_airport = %s 
                                AND departure_date >= %s
                                AND (departure_date > %s OR (departure_date = %s AND departure_time > CURRENT_TIME()))
                                """
                cursor.execute(departure_query, (departure_airport, arrival_airport, departure_date))
                departure_flights = cursor.fetchall()

                # Fetch flights for the return leg
                return_query = """
                            SELECT * 
                            FROM Flight 
                            WHERE departure_airport = %s 
                                AND arrival_airport = %s 
                                AND departure_date >= %s
                            """
                if return_date > departure_date:
                    cursor.execute(return_query, (arrival_airport, departure_airport, return_date))
                    return_flights = cursor.fetchall()
                else:
                    return render_template('search.html', error='Please select a Return Date after the Departure Date')

            # Combine both sets of flights for rendering
            flights = {"departure": departure_flights, "return": return_flights}

            return render_template('search.html', flights=flights)
        
    return render_template('search.html', error=None)

'''
Displays the available tickets related to the flight selected.
Has view available tickets, will display nothing if all booked.
'''
@app.route('/available_tickets', methods=['GET', 'POST'])
def available_tickets():
    conn.ping()

    selected_ticket_id = request.form.get('selected_ticket_id')
    flight_num = request.form.get('flight_num')
    airline_name = request.form.get('airline_name')
    departure_date = request.form.get('departure_date')
    departure_time = request.form.get('departure_time')
    airplane_id = request.form.get('airplane_id')
    flight_status = request.form.get('flight_status')

    show_tickets_query = """ 
                        SELECT *
                        FROM Ticket as t
                        NATURAL JOIN Flight as f
                        WHERE t.flight_num = %s
                            AND t.airline_name = %s
                            AND t.departure_date = %s
                            AND t.departure_time = %s
                            AND t.airplane_id = %s
                            AND t.ticket_id NOT IN (SELECT ticket_id FROM Purchase);       
                        """
    
    with conn.cursor() as cursor:
        cursor.execute(show_tickets_query, (flight_num, airline_name, departure_date, departure_time, airplane_id))
        tickets = cursor.fetchall()

    return render_template('available_tickets.html', tickets=tickets, flight_status=flight_status)

'''
Will allow logged-in customers to purchase tickets that were previously selected.
Price is calculated according to number of seats available.
    If more than 80% of the plane is filled, increase price by 25%.
Displays purchase successful page if successful, updates database accordingly.
'''
@app.route('/purchase_tickets/<int:ticket_id>', methods=['GET', 'POST'])
@customer_protected_route
def purchase_tickets(ticket_id):
    conn.ping()
    if request.method == 'POST':
        print("ticket_id=", ticket_id)

        get_airplane_id = """
            SELECT airplane_id
            FROM Ticket as t
            WHERE t.ticket_id = %s
        """
        with conn.cursor() as cursor1:
            cursor1.execute(get_airplane_id, (ticket_id,))
            result1 = cursor1.fetchone()
            airplane_id = result1['airplane_id']

        # Get num_seats for the airplane
        get_num_seats = """
            SELECT num_seats
            FROM Airplane as a
            WHERE a.airplane_id = %s
        """
        with conn.cursor() as cursor2:
            cursor2.execute(get_num_seats, (airplane_id,))
            result2 = cursor2.fetchone()
            num_seats = result2['num_seats']  # this is the denominator

        get_flight_num = """
                        SELECT flight_num
                        FROM Flight as f NATURAL JOIN Ticket as t
                        WHERE t.ticket_id = %s
                        """

        with conn.cursor() as cursor3:
            cursor3.execute(get_flight_num, (ticket_id,))
            result3 = cursor3.fetchone()
            flight_num = result3['flight_num']

        get_seats_taken = """
                            SELECT COUNT(ticket_id) AS total_count
                            FROM Purchase as p NATURAL JOIN Ticket as t
                            WHERE t.flight_num = %s
                            GROUP BY t.flight_num;                            
                            """
        
        with conn.cursor() as cursor4:
            cursor4.execute(get_seats_taken, (flight_num,))
            result4 = cursor4.fetchone()
            seats_taken = result4['total_count'] if result4 else 0 # this is the numerator

        get_base_price = """
                        SELECT ticket_base_price
                        FROM Flight as f NATURAL JOIN Ticket as t
                        WHERE t.ticket_id = %s
                        """

        with conn.cursor() as cursor5:
            cursor5.execute(get_base_price, (ticket_id,))
            result5 = cursor5.fetchone()
            base_price = result5['ticket_base_price']

        get_departure_date = """
                            SELECT departure_date
                            FROM Ticket as t
                            WHERE t.ticket_id = %s
                        """
        with conn.cursor() as cursor6:
            cursor6.execute(get_departure_date, (ticket_id,))
            result6 = cursor6.fetchone()
            departure_date = result6['departure_date']

        get_departure_time = """
                    SELECT departure_time
                    FROM Ticket as t
                    WHERE t.ticket_id = %s
                """
        with conn.cursor() as cursor7:
            cursor7.execute(get_departure_time, (ticket_id,))
            result7 = cursor7.fetchone()
            departure_time = result7['departure_time']

        current_datetime = datetime.now()

        customer_email = session.get("email")
        purchase_date = current_datetime.date()
        purchase_time = current_datetime.time()

        # Will not allow users to purchase tickets departing before current date
        if (departure_date < purchase_date) or (departure_date == purchase_date and departure_time < purchase_time):
            return redirect(url_for('search'))
        
        if (seats_taken + 1) / num_seats >= 0.8:
            ticket_sold_price = base_price * Decimal(1.25)
        else:
            ticket_sold_price = base_price

        card_type = request.form.get('card_type')
        card_number = request.form.get('card_number')
        expiration_date = request.form.get('expiration_date')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')

        print("Form Data:", request.form)
        
        if not card_type or not card_number or not expiration_date or not first_name or not last_name or not email:
            error_message = "All fields are required."
            return render_template('purchase_tickets.html', ticket_id=ticket_id, error_message=error_message)

        # Use placeholders in the SQL query
        purchase_insert = """
            INSERT INTO Purchase VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
        """

        # Execute the query with the provided values
        with conn.cursor() as cursor:
            cursor.execute(purchase_insert, (
                ticket_id, customer_email, purchase_date, purchase_time,
                ticket_sold_price, card_type, card_number, expiration_date,
                first_name, last_name, email
            ))

        # Commit the transaction
        conn.commit()
        conn.close()

    return render_template('purchase_success.html', ticket_id=ticket_id, ticket_sold_price=ticket_sold_price, purchase_date=purchase_date, purchase_time=purchase_time, card_type=card_type, first_name=first_name, last_name=last_name, email=email)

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
    conn.ping()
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
    conn.ping()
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
    conn.ping()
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
    conn.ping()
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
    query = 'SELECT * FROM Airline_Staff WHERE staff_username= %s'
    cursor.execute(query, (username,))

    # stores the results in a variable
    check_username_data = cursor.fetchone()
    error = None

    # check if airline exists for staff registering
    cursor1 = conn.cursor()
    check_airline_query = 'SELECT * FROM Airline WHERE airline_name= %s'
    cursor1.execute(check_airline_query, (airline_name,))
    check_airline_data = cursor1.fetchone()

    if (check_airline_data is None):
        error = "Your airline company does not exist."
        return render_template('staff_register.html', error=error)

    if(check_username_data):
        #If first query returns data, then user exists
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

#customer homepage, automatically displays future flights, gets customer email from session
#and uses that to get first and last name to be displayed
@app.route('/customer_home')
@customer_protected_route
def customer_home():

    conn.ping()
    email = session['email']
    print(email , 'from customer home')

    # Retrieve customer's first name and last name from database
    cursor1 = conn.cursor()
    name_query = 'SELECT first_name, last_name FROM Customer WHERE customer_email = %s'
    cursor1.execute(name_query, (email))

    customer_data = cursor1.fetchone()
    cursor1.close()
    first_name = customer_data['first_name']
    last_name = customer_data['last_name']

    #gets future flights
    cursor3 = conn.cursor()
    query = '''SELECT T.ticket_id, F.flight_num, F.departure_date, F.departure_time, F.airline_name, F.airplane_id, F.flight_status
        FROM Ticket T
        JOIN Flight F
        ON T.flight_num = F.flight_num AND T.departure_date = F.departure_date AND T.departure_time = F.departure_time
            AND T.airline_name = F.airline_name AND T.airplane_id = F.airplane_id
        JOIN Purchase P
        ON T.ticket_id = P.ticket_id
        WHERE P.customer_email = %s AND (F.departure_date > CURRENT_DATE() OR (F.departure_date = CURRENT_DATE() AND F.departure_time > CURRENT_TIME()));
        '''
    cursor3.execute(query, (email))
    data2 = cursor3.fetchall()
    cursor3.close()
    return render_template('customer_home.html', first_name=first_name, last_name=last_name, future_flights=data2)

@app.route('/cancel_trip', methods=['GET', 'POST'])
@customer_protected_route
def cancel_trip():
    ticket_id = request.form['ticket_id']
    delete_purchase = """
                    DELETE FROM Purchase 
                    WHERE Purchase.ticket_id = %s
                    """
    try:
        with conn.cursor() as cursor:
            cursor.execute(delete_purchase, (ticket_id))
            conn.commit()
        return render_template('cancel_trip_success.html')
    except Exception:
        print("can't cancel")
        return redirect(url_for('customer_home'))

    # Pass first name and last name to the template
    # return render_template('past_flights.html', first_name=first_name, last_name=last_name, flights=data1)


#let customers see their past flights, if none, says so. gets email from session
#and uses that to search for name to be displayed
@app.route('/past_flights', methods=['GET', 'POST'])
@customer_protected_route
def past_flights():
    email = session['email']
    # Retrieve customer's first name and last name from database
    cursor1 = conn.cursor()
    name_query = 'SELECT first_name, last_name FROM Customer WHERE customer_email = %s'
    cursor1.execute(name_query, (email))

    customer_data = cursor1.fetchone()
    cursor1.close()
    first_name = customer_data['first_name']
    last_name = customer_data['last_name']

    #gets the past flights of the customer logged in 
    cursor2 = conn.cursor()
    query = '''SELECT flight_num, departure_date, departure_time, airline_name, airplane_id, rate, comment 
            FROM Had 
            WHERE customer_email = %s AND departure_date < CURRENT_DATE() OR (departure_date = CURRENT_DATE() AND departure_time < CURRENT_TIME()) ORDER BY departure_date
            '''
    cursor2.execute(query, (email))
    data1 = cursor2.fetchall()

    cursor2.close()
    # Pass first name and last name to the template
    return render_template('past_flights.html', first_name=first_name, last_name=last_name, flights=data1)


@app.route('/rate_comment', methods=['GET', 'POST'])
@customer_protected_route
def rate_comment():
    email = session['email']
    cursor2 = conn.cursor()
    flight_num = request.form['flight_num']
    airline = request.form['airline_name']
    rate = request.form['rate']
    comment = request.form['comment']

    #updates the customer's past flight's rate and comment
    rate_comment_query = '''UPDATE Had 
        SET rate = %s, comment = %s
        WHERE flight_num = %s AND airline_name = %s AND customer_email = %s
        '''
    cursor2.execute(rate_comment_query, (rate, comment, flight_num, airline, email))
    conn.commit()
    cursor2.close()
    return redirect(url_for('past_flights'))


# Currently displays "Welcome Airline Staff: first_name last_name"
#gets username from session, uses that to do query for getting airline name, and staff name
#automatically shows future flights that are within 30 days from today that are in the airline the staff works at
@app.route('/staff_home', methods=['GET', 'POST'])
@staff_protected_route
def staff_home():
    conn.ping()
    username = session['username']

    #gets the staff name and staff's airline
    cursor = conn.cursor()
    query = 'SELECT staff_firstname, staff_lastname, airline_name FROM Airline_Staff WHERE staff_username = %s'

    cursor.execute(query, (username,))

    staff_data = cursor.fetchone()
    cursor.close()
    first_name = staff_data['staff_firstname']
    last_name = staff_data['staff_lastname']
    airline_name = staff_data['airline_name']

    #default show future flights within 30 days
    cursor2 = conn.cursor()
    query = '''SELECT *
                FROM Flight
                WHERE airline_name = %s
                AND ((departure_date > CURRENT_DATE() AND departure_date <= CURRENT_DATE() + 30)
                    OR (departure_date = CURRENT_DATE() AND departure_time >= CURRENT_TIME()))
                ORDER BY departure_date, departure_time'''
    cursor2.execute(query, (airline_name,))
    data = cursor2.fetchall()
    cursor2.close()
    return render_template('staff_home.html', first_name=first_name, last_name=last_name, airline_name=airline_name, future_flights=data)

#Allows staff to search for a flight ONLY in their airline based on the departure and arrival airport as well as dates
#shows flights that match the given criteria that we asked for
#uses username in session to find the airline name and use that airline name in query to search for flights
@app.route('/flight_inrange', methods=['GET', 'POST'])
def flight_inrange():
    if ('username' in session): 
        username = session['username']
        cursor = conn.cursor()
        #get airline name and staff name
        query = 'SELECT staff_firstname, staff_lastname, airline_name FROM Airline_Staff WHERE staff_username = %s'
        cursor.execute(query, (username))
        staff_data = cursor.fetchone()
        cursor.close()
        first_name = staff_data['staff_firstname']
        last_name = staff_data['staff_lastname']
        airline_name = staff_data['airline_name']

        #ask for departure and arrival dates and airports for the query of searching for flights in range
        if request.method == 'POST':
            cursor3 = conn.cursor()
            departure_airport = request.form["departure_airport"]
            arrival_airport = request.form["arrival_airport"]
            departure_date = request.form["departure_date"]
            arrival_date = request.form["arrival_date"]

            #search for flights within the range
            search_query = ''' SELECT *
                    FROM Flight
                    WHERE airline_name = %s AND departure_airport = %s AND arrival_airport = %s
                    AND (departure_date >= %s AND arrival_date <= %s)
                    ORDER BY departure_date, departure_time'''
            cursor3.execute(search_query, (airline_name, departure_airport, arrival_airport, departure_date, arrival_date))
            flights = cursor3.fetchall()
            cursor3.close
            return render_template('staff_home.html', first_name=first_name, last_name=last_name, airline_name=airline_name, future_flights=flights)

#staff: view customers of a certain flight
#gets the flight info from staff home page, uses that to compare to customer's purchased flights
#shows all the customers that have purchased a ticket of that flight shown 
@app.route('/view_customers', methods=['GET', 'POST'])
def view_customers():
    if ('username' in session): 
        #get this from staff homepage
        flight_num = request.form.get('flight_num')
        departure_date = request.form.get('departure_date')
        departure_time = request.form.get('departure_time')
        airline_name = request.form.get('airline_name')
        airplane_id = request.form.get('airplane_id')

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
        return render_template('view_customers.html', list_customers=customers, flight_num=flight_num) 


#staff: displays the flight clicked, along with the average rating
#on the bottom, shows a list of all the ratings and comments and by which customer email
#gets required info from the staff home page uses that to compare with past flights
# and to get rate and comment and customer email from that. 

@app.route('/view_flightratings', methods=['GET', 'POST'])
@staff_protected_route
def view_flightratings():
    flight_num = request.form.get('flight_num')
    departure_date = request.form.get('departure_date')
    departure_time = request.form.get('departure_time')
    airline_name = request.form.get('airline_name')
    airplane_id = request.form.get('airplane_id')
    cursor = conn.cursor()
    #calculates the average rating of the flight, also checks if the flight is in had and returns the ones that are in had, else none for average rating
    query = '''SELECT F.flight_num, F.departure_date, F.departure_time, F.airline_name, F.airplane_id, AVG(H.rate) AS average_rating
            FROM Flight F LEFT JOIN Had H ON F.flight_num = H.flight_num
            AND F.departure_date = H.departure_date
            AND F.departure_time = H.departure_time
            AND F.airline_name = H.airline_name
            AND F.airplane_id = H.airplane_id
            WHERE F.flight_num = %s AND F.departure_date = %s AND F.departure_time = %s AND F.airline_name = %s AND F.airplane_id = %s
            GROUP BY
                F.flight_num,
                F.departure_date,
                F.departure_time,
                F.airline_name,
                F.airplane_id
            '''
    cursor.execute(query, (flight_num, departure_date, departure_time, airline_name, airplane_id))
    flights = cursor.fetchall()
    cursor.close()
    #show the rate, comments and customer emails of that flight
    cursor2 = conn.cursor()
    query = ''' SELECT H.rate, H.comment, H.customer_email
            FROM Had H
            WHERE H.flight_num = %s AND H.departure_date = %s AND H.departure_time = %s AND H.airline_name = %s AND H.airplane_id = %s
            '''
    cursor2.execute(query, (flight_num, departure_date, departure_time, airline_name, airplane_id))
    ratings = cursor2.fetchall()
    cursor2.close()
    return render_template('view_flightratings.html', future_flights=flights, results=ratings)

#staff: view the most frequent customer
#gets the username from session and retrieves the airline name from that
#create a view to store the count of the customer's purchases 
#from that view, take a distinct costumer who has the most
@app.route('/view_freqcustomer', methods=['GET', 'POST'])
@staff_protected_route
def view_freqcustomer():
        username = session['username']
        cursor = conn.cursor()
        query = 'SELECT airline_name FROM Airline_Staff WHERE staff_username = %s'
        cursor.execute(query, (username))
        staff_data = cursor.fetchone()
        cursor.close()
        airline_name = staff_data['airline_name']

        cursor4 = conn.cursor()
        # Check if the view already exists
        check_view_query = "SHOW TABLES LIKE 'CustomerFrequency'"
        cursor4.execute(check_view_query)
        view_exists = cursor4.fetchone()
        #create view that calculates the frequency of the customers purchases
        if not view_exists:
            cursor3 = conn.cursor()
            query =  ''' CREATE VIEW CustomerFrequency AS
                SELECT
                    C.customer_email,
                    C.first_name,
                    C.last_name,
                    COUNT(*) AS frequency
                FROM
                    Customer C
                    JOIN Purchase P ON C.customer_email = P.customer_email
                    JOIN Ticket T ON P.ticket_id = T.ticket_id
                    JOIN Flight F ON T.flight_num = F.flight_num
                WHERE
                    F.airline_name = %s
                    AND P.purchase_date >= CURRENT_DATE() - 365
                GROUP BY
                    C.customer_email, C.first_name, C.last_name;
                '''
            cursor3.execute(query, (airline_name))
            conn.commit()
            cursor3.close()
        #if view exists, compare with itself to see which person has the highest frequency 
        if view_exists:
            cursor5 = conn.cursor()
            query2 = '''            
                    SELECT DISTINCT T.customer_email, T.first_name, T.last_name
                    FROM CustomerFrequency AS T, CustomerFrequency AS S
                    WHERE T.frequency > S.frequency
                    '''
            cursor5.execute(query2)
            person = cursor5.fetchall()
            cursor5.close()
        return render_template('view_freqcustomer.html', airline_name=airline_name, freqcustomer=person)

#staff: view customer's had flights
#gets the airline name from session, gets the customer email from the view customer page
@app.route('/view_customerhadflights', methods=['GET', 'POST'])
@staff_protected_route
def view_customerhadflights():
    #query to get airline name
    username = session['username']
    cursor = conn.cursor()
    query = 'SELECT airline_name FROM Airline_Staff WHERE staff_username = %s'
    cursor.execute(query, (username))
    staff_data = cursor.fetchone()
    cursor.close()
    airline_name = staff_data['airline_name']
    #get customer email from view customer page
    customer_email = request.form.get('customer_email')
    #gets the past flights of the customer
    cursor1 = conn.cursor()
    had_query = '''SELECT flight_num, departure_date, departure_time, airline_name, airplane_id
            FROM Had 
            WHERE customer_email = %s AND airline_name = %s AND (departure_date < CURRENT_DATE() OR (departure_date = CURRENT_DATE() AND departure_time < CURRENT_TIME()))
            ORDER BY departure_date
            '''
    cursor1.execute(had_query, (customer_email, airline_name))
    had_flights = cursor1.fetchall()
    cursor1.close()
    return render_template('view_customerhadflights.html', hadflights=had_flights, airline_name=airline_name)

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

'''
Allows logged-in staff to add flights given necessary information.
Updates database tables accordingly.
'''
@app.route('/add_flight', methods=['GET','POST'])
@staff_protected_route
def add_flight():
    username = session['username']
    if request.method == "POST":

        current_datetime = datetime.now()
        purchase_date = current_datetime.date()
        purchase_time = current_datetime.time()

        get_airline_name = """
                        SELECT airline_name
                        FROM Airline_Staff
                        WHERE staff_username = %s
                        """
        with conn.cursor() as cursor:
            cursor.execute(get_airline_name, (username,))
            result = cursor.fetchone()

        if result:
            airline_name = result['airline_name']
            flight_num = request.form.get('flight_num')
            departure_date = request.form.get('departure_date')
            departure_time = request.form.get('departure_time')
            airplane_id = request.form.get('airplane_id')
            departure_airport = request.form.get('departure_airport')
            arrival_airport = request.form.get('arrival_airport')
            arrival_date = request.form.get('arrival_date')
            arrival_time = request.form.get('arrival_time')
            ticket_base_price = request.form.get('ticket_base_price')
            flight_status = request.form.get('flight_status')

            check_maintenance_query = """
                                      SELECT *
                                      FROM Maintenance_period
                                      WHERE airplane_id = %s
                                      AND (
                                           (%s BETWEEN start_date AND end_date)
                                           OR (%s BETWEEN start_date AND end_date)
                                      """
            with conn.cursor() as cursor:
                cursor.execute(check_maintenance_query, (airplane_id, departure_date, arrival_date))
                maintenance_result = cursor.fetchone()

            if maintenance_result: # airplane is under maintenance during time
                error_message = "The airplane is under maintenance during that time."
                return render_template('add_flight.html', error_message=error_message)
              
            if (departure_date < purchase_date) or (departure_date == purchase_date and departure_time < purchase_time):
                return redirect(url_for('staff_home'))

            flight_insert = """
                            INSERT INTO Flight VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s         
                            )
                            """
            try:
                with conn.cursor() as cursor:
                    cursor.execute(flight_insert, (
                        flight_num, departure_date, departure_time, airline_name,
                        airplane_id, departure_airport, arrival_airport, arrival_date,
                        arrival_time, ticket_base_price, flight_status))
                    conn.commit()
                    conn.close()
                return render_template('flight_added_success.html') 
            except Exception as e:
                # Ensures correct foreign key dependencies 
                print(f"Error: {e}")
                return redirect(url_for('staff_home'))
            
    return render_template('add_flight.html')

'''
Allows logged-in staff to add airplanes given necessary information.
Updates database tables accordingly.
'''
@app.route('/add_airplane', methods=['GET','POST'])
@staff_protected_route
def add_airplane():
    username = session['username']
    if request.method == "POST":
        get_airline_name = """
                        SELECT airline_name
                        FROM Airline_Staff
                        WHERE staff_username = %s
                        """
        with conn.cursor() as cursor:
            cursor.execute(get_airline_name, (username,))
            result = cursor.fetchone()

        if result:
            airplane_id = request.form.get('airplane_id')
            airline_name = result['airline_name']
            num_seats = request.form.get('num_seats')
            manufacturing_company = request.form.get('manufacturing_company')
            model_num = request.form.get('model_num')
            manufacturing_date = request.form.get('manufacturing_date')
            
            plane_insert = """
                            INSERT INTO Airplane VALUES (
                            %s, %s, %s, %s, %s, %s 
                            )
                            """
            # The only foreign key dependency is airline name, which was verified when staff registered.
            with conn.cursor() as cursor2:
                cursor2.execute(plane_insert, (
                    airplane_id, airline_name, num_seats, manufacturing_company,
                    model_num, manufacturing_date
                ))

            conn.commit()
            conn.close()
    
    return render_template('add_airplane.html')


@app.route('/airplane_added_success/<airline_name>')
@staff_protected_route
def airplane_added_success(airline_name):
    display_airplanes_owned = """
                            SELECT *
                            FROM Airplane
                            WHERE airline_name = %s
                            """
    
    with conn.cursor() as cursor:
        cursor.execute(display_airplanes_owned, (airline_name,))
        airplanes = cursor.fetchall()

    conn.commit()
    conn.close()
    return render_template('airplane_added_success.html', airplanes=airplanes)


'''
Allows logged-in staff to add airports given necessary information.
Updates database tables accordingly.
'''
@app.route('/add_airport', methods=['GET', 'POST'])
@staff_protected_route
def add_airport():
    if request.method == "POST":
        username = session['username']
        code = request.form.get('code')
        airport_name = request.form.get('airport_name')
        city = request.form.get('city')
        country = request.form.get('country')
        num_terminals = request.form.get('num_terminals')
        airport_type = request.form.get('airport_type')

        # Check if code is provided
        if not code:
            return render_template('error.html', error_message='Airport code cannot be empty.')

        airport_insert = """
                        INSERT INTO Airport VALUES (
                        %s, %s, %s, %s, %s, %s
                        )
                        """
        try:
            with conn.cursor() as cursor:
                cursor.execute(airport_insert, (
                    code, airport_name, city, country, num_terminals, airport_type))
                conn.commit()
                conn.close()
            return render_template('airport_added_success.html') 
        except Exception as e:
            # Log the exception or handle it as needed
            print(f"Error: {e}")
            return redirect(url_for('staff_home'))
        
    return render_template('add_airport.html')    

'''
Allows logged-in staff to view revenue from past month and past year.
Directs staff to another page automatically that displays results.
'''
@app.route('/revenue', methods=["GET", "POST"])
@staff_protected_route
def revenue():
    conn.ping()
    username = session['username']
    get_airline_name = """
                        SELECT airline_name
                        FROM Airline_Staff
                        WHERE staff_username = %s
                        """
    with conn.cursor() as cursor:
        cursor.execute(get_airline_name, (username,))
        result = cursor.fetchone()
        airline_name = result['airline_name']

    get_revenue_last_month = """
                        SELECT
                            F.airline_name,
                            SUM(P.ticket_sold_price) AS total_revenue
                        FROM
                            Purchase P
                        JOIN
                            Ticket T ON P.ticket_id = T.ticket_id
                        JOIN
                            Flight F ON T.flight_num = F.flight_num
                                AND T.departure_date = F.departure_date
                                AND T.departure_time = F.departure_time
                                AND T.airline_name = F.airline_name
                                AND T.airplane_id = F.airplane_id
                        WHERE
                            p.purchase_date >= CURRENT_DATE() - 30
                            AND p.purchase_date = CURRENT_DATE()
                        GROUP BY
                            airline_name;
                        """    
    
    with conn.cursor() as cursor1:
        cursor1.execute(get_revenue_last_month)
        revenue_last_month = cursor1.fetchone()

    get_revenue_last_year = """
                        SELECT
                            F.airline_name,
                            SUM(P.ticket_sold_price) AS total_revenue
                        FROM
                            Purchase P
                        JOIN
                            Ticket T ON P.ticket_id = T.ticket_id
                        JOIN
                            Flight F ON T.flight_num = F.flight_num
                                AND T.departure_date = F.departure_date
                                AND T.departure_time = F.departure_time
                                AND T.airline_name = F.airline_name
                                AND T.airplane_id = F.airplane_id
                        WHERE
                            p.purchase_date >= CURRENT_DATE() - 365
                            AND p.purchase_date = CURRENT_DATE()
                        GROUP BY
                            F.airline_name;        
                        """
    with conn.cursor() as cursor2:
        cursor2.execute(get_revenue_last_year)
        revenue_last_year = cursor2.fetchone()

    conn.commit()
    conn.close()

    return render_template('revenue.html', revenue_last_month=revenue_last_month, revenue_last_year=revenue_last_year)

@app.route('/change_flight_status_page')
@staff_protected_route
def change_flight_status_page():
    return render_template('change_flight_status_page.html')

@app.route('/change_flight_status', methods=['POST'])
def change_flight_status():
    flight_num = request.form['flight_num']
    departure_date = request.form['departure_date']
    departure_time = request.form['departure_time']
    departure_time = departure_time + ':00' # Convert so SQL can understand

    airline_name = request.form['airline_name']
    airplane_id = request.form['airplane_id']
    new_flight_status = request.form['new_flight_status']

    # Retrieve flight from the database
    cursor = conn.cursor()
    query = '''SELECT flight_status FROM Flight 
               WHERE flight_num = %s AND departure_date = %s AND departure_time = %s 
               AND airline_name = %s AND airplane_id = %s'''
    cursor.execute(query, (flight_num, departure_date, departure_time, airline_name, airplane_id))
    flight = cursor.fetchone()
    current_flight_status = flight['flight_status'] if flight else None
    cursor.close()

    # Change status if flight exists
    if current_flight_status is not None:
        cursor = conn.cursor()
        update_query = '''UPDATE Flight SET flight_status = %s 
                          WHERE flight_num = %s AND departure_date = %s AND departure_time = %s 
                          AND airline_name = %s AND airplane_id = %s'''
        cursor.execute(update_query, (new_flight_status, flight_num, departure_date, departure_time, airline_name, airplane_id))
        conn.commit()
        cursor.close()
        # ADD SUCCESS MESSAGE IF POSSIBLE
        return redirect(url_for('staff_home'))
    else:
        error_message = "Flight not found"
        return render_template('change_flight_status_page.html', error_message=error_message)

@app.route('/schedule_maintenance_page')
@staff_protected_route
def schedule_maintenance_page():
    return render_template('schedule_maintenance_page.html')

@app.route('/schedule_maintenance', methods=['GET', 'POST'])
def schedule_maintenance():
    username = session['username']
    if request.method == "POST":
        get_airline_name_query = """
                           SELECT airline_name
                           FROM Airline_Staff
                           WHERE staff_username = %s
                           """
        with conn.cursor() as cursor:
            cursor.execute(get_airline_name_query, (username,))
            data = cursor.fetchone()
            airline_name = data['airline_name']

        if data:
            airplane_id = request.form['airplane_id']
            start_date = request.form['start_date']
            start_time = request.form['start_time'] + ':00' # Convert so SQL can understand
            end_date = request.form['end_date']
            end_time = request.form['end_time'] + ':00' # Convert so SQL can understand

            cursor = conn.cursor()
            query = '''INSERT INTO Maintenance_period
                       VALUES (%s, %s, %s, %s, %s, %s)'''
            cursor.execute(query, (airline_name, airplane_id, start_date, end_date, start_time, end_time))
            conn.commit()
            cursor.close()

            success_message = "Maintenance scheduled successfully"
            return render_template('schedule_maintenance_page.html', success_message=success_message)
    else:
        return render_template('schedule_maintenance_page.html')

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
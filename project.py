# Import Flask Library
# render_template sends back html files from templates folder
from flask import Flask, render_template, request, session, url_for, redirect
from datetime import date
from dateutil.relativedelta import relativedelta #pip install python-dateutil
import pymysql.cursors
from datetime import datetime
from functools import wraps

# Initialize the app from Flask
app = Flask(__name__)

# Configure MySQL
conn = pymysql.connect(host='localhost',
                       user='root',
                       password='root', # MAKE SURE TO CHANGE PASSWORD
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

@app.route('/available_tickets', methods=['GET', 'POST'])
def available_tickets():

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

    return render_template('available_tickets.html', tickets=tickets)

@app.route('/purchase_tickets/<int:ticket_id>', methods=['GET', 'POST'])
@customer_protected_route
def purchase_tickets(ticket_id):
    if request.method == 'POST':
        print("ticket_id=", ticket_id)

        get_ticket_sold_price = """

"""

        current_datetime = datetime.now()

        customer_email = session.get("email")
        purchase_date = current_datetime.date()
        purchase_time = current_datetime.time()
        ticket_sold_price = 10  
        card_type = request.form.get('card_type')
        card_number = request.form.get('card_number')
        expiration_date = request.form.get('expiration_date')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')

        print(customer_email)
        print(purchase_date)
        print(purchase_time)
        print(card_type)
        print(card_number)
        print(expiration_date)
        print(first_name)
        print(last_name)
        print(email)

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
        return render_template('purchase_success.html', ticket_id=ticket_id, purchase_date=purchase_date, purchase_time=purchase_time, card_type=card_type, first_name=first_name, last_name=last_name, email=email)

    return render_template('purchase_tickets.html')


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

#customer homepage, automatically displays future flights, gets customer email from session
#and uses that to get first and last name to be displayed
@app.route('/customer_home')
@customer_protected_route
def customer_home():
    email = session['email'] 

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

#allows the customer to rate and comment on their flights based on the forms they fill out
#we ask for flight number, airline name, the rating and their comment
#it can also update rates and comments that they have already wrote
#it gets the email from session and matches that email to their past flights
@app.route('/rate_comment', methods=['GET', 'POST'])
@customer_protected_route
def rate_comment():
    email = session['email']
    print('imhere', email)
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
    username = session['username']

    #gets the staff name and staff's airline
    cursor = conn.cursor()
    query = 'SELECT staff_firstname, staff_lastname, airline_name FROM Airline_Staff WHERE staff_username = %s'
    cursor.execute(query, (username))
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
    cursor2.execute(query, (airline_name))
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

@app.route('/add_flight', methods=['GET','POST'])
@staff_protected_route
def add_flight():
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
            
            flight_insert = """
                            INSERT INTO Flight VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s         
                            )
                            """
            
            print("flight num: ", flight_num)
            print("departure_date: ", departure_date)
            
            with conn.cursor() as cursor:
                cursor.execute(flight_insert, (
                    flight_num, departure_date, departure_time, airline_name,
                    airplane_id, departure_airport, arrival_airport, arrival_date,
                    arrival_time, ticket_base_price, flight_status
                ))

            conn.commit()
            conn.close()
            return render_template('flight_added_success.html')
    
    return render_template('add_flight.html')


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
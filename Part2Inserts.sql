-- One airline name "Jet Blue"
insert into Airline values ('Jet Blue');

-- For last user case (ROSIE)
insert into Airline values ('Air NZ');
insert into Flight values (
    'NZ123',
    '2022-11-08',
    '09:00:00',
    'Air NZ',
    'testPlane',
    'AKL',
    'JFK',
    '2023-11-09',
    '12:00:00',
    1000.00,
    'On Time'
);
insert into Flight values (
    'NZ456',
    '2023-12-01',
    '09:00:00',
    'Air NZ',
    'testPlane',
    'AKL',
    'JFK',
    '2023-11-09',
    '12:00:00',
    1000.00,
    'On Time'
);
insert into Flight values (
    'NZ789',
    '2023-12-02',
    '09:00:00',
    'Air NZ',
    'testPlane',
    'AKL',
    'JFK',
    '2023-11-09',
    '12:00:00',
    500.00,
    'On Time'
);


insert into Ticket values (100, 'NZ123', '2022-11-08', '09:00:00', 'AirNZ', 'testPlane');
insert into Ticket values (200, 'NZ123', '2022-11-08', '09:00:00', 'AirNZ', 'testPlane');
insert into Ticket values (300, 'NZ123', '2022-11-08', '09:00:00', 'AirNZ', 'testPlane');
insert into Ticket values (400, 'NZ123', '2022-11-08', '09:00:00', 'AirNZ', 'testPlane');
insert into Ticket values (500, 'NZ123', '2022-11-08', '09:00:00', 'AirNZ', 'testPlane');


-- At least two airpods named "JFK" in NYC and "PVG" in Shanghai
insert into Airport values ('JFK', 'John F. Kennedy Airport', 'New York City', 'USA', 5, 'International');
insert into Airport values ('PVG', 'Shanghai Pudong International Airport', 'Shanghai', 'China', 2, 'International');

-- Insert at least three customers with appropriate names and other attributes
insert into Customer values ('rw@nyu.edu', 'Rosie', 'Wang', 'password1', 1, 'MetroTech 1', '10A', 'Brooklyn', 'NY', '11201', 'AA111', '2023-11-07', 'New Zealand', '2000-01-01');
insert into Customer values ('sc@nyu.edu', 'Selena', 'Cheung', 'password2', 2, 'MetroTech 2', '20B', 'Brooklyn', 'NY', '11201', 'BB222', '2023-11-07', 'USA', '2000-01-01');
insert into Customer values ('sm@nyu.edu', 'Sejuti', 'Mannan', 'password3', 3, 'MetroTech 3', '30C', 'Brooklyn', 'NY', '11201', 'CC3333', '2023-11-07', 'USA', '2000-01-01');

-- Insert at least three airplanes
insert into Airplane values ('A380Plane1', 'Jet Blue', 853, 'Airbus', 'A380', '2023-01-01');
insert into Airplane values ('747Plane1', 'Jet Blue', 660, 'Boeing', '747', '2020-01-01');
insert into Airplane values ('A380Plane2', 'Jet Blue', 853, 'Airbus', 'A380', '2010-01-01');

-- Insert at least one airline staff working for Jet Blue
insert into Airline_Staff values ('BobPilot', 'Jet Blue', 'password123', 'Bob', 'Pilot', '2000-01-01');
insert into Airline_Staff values ('JackA', 'Jet Blue', 'password112', 'Jack', 'AirHostess', '1990-01-01');
insert into Airline_Staff values ('JillCleaner', 'Jet Blue', 'password668', 'Jill', 'Cleaner', '1995-01-01');

-- Insert several flights with on-time and delayed statuses
insert into Flight values (
    'B12345',
    '2023-11-08',
    '09:00:00',
    'Jet Blue',
    'A380Plane1',
    'JFK',
    'PVG',
    '2023-11-09',
    '12:00:00',
    1000.00,
    'On Time'
);
insert into Flight values (
    'B47291',
    '2023-11-15',
    '13:04:00',
    'Jet Blue',
    '747Plane1',
    'PVG',
    'JFK',
    '2023-10-12',
    '16:00:00',
    1481.00,
    'On Time'
);
insert into Flight values (
    'B9102',
    '2023-03-10',
    '10:04:50',
    'Jet Blue',
    'A380Plane2',
    'CDG',
    'YYZ',
    '2023-03-11',
    '11:06:00',
    982.30,
    'Delayed'
);
insert into Flight values (
    'B9999',
    '2023-12-31',
    '10:01:23',
    'Jet Blue',
    'A380Plane2',
    'AKL',
    'JFK',
    '2024-01-01',
    '01:11:023',
    800.00,
    'On Time'
);
INSERT INTO Flight VALUES ( 'PVGJFK', '2023-09-20', '08:45:00', 'Jet Blue', '747Plane1', 'PVG', 'JFK', '2023-09-20', '11:30:00', 920.75, 'On Time' );
-- Flight from PVG to JFK
INSERT INTO Flight VALUES (
    'PVGJFK',
    '2024-01-15',
    '14:30:00',
    'Jet Blue',
    'A380Plane1',
    'PVG',
    'JFK',
    '2024-01-15',
    '16:30:00',
    950.50,
    'On Time'
);
-- Flight from JFK to PVG
INSERT INTO Flight VALUES (
    'JFKPVG',
    '2023-07-08',
    '12:45:00',
    'Jet Blue',
    '747Plane1',
    'JFK',
    'PVG',
    '2023-07-08',
    '15:30:00',
    1200.25,
    'On Time'
);
INSERT INTO Flight VALUES ( 'JFKPVG', '2023-09-25', '10:30:00', 'Jet Blue', '747Plane1', 'JFK', 'PVG', '2023-09-25', '13:15:00', 980.75, 'On Time' );
INSERT INTO Flight VALUES ( 'PVGJFK', '2023-12-15', '16:45:00', 'Jet Blue', 'A380Plane2', 'PVG', 'JFK', '2023-12-15', '19:30:00', 1050.20, 'Scheduled' );


-- Insert some tickets for corresponding flights and insert some purchase records (customers bought some tickets)
insert into Ticket values (10, 'B12345', '2023-11-08', '09:00:00', 'Jet Blue', 'A380Plane1');
insert into Purchase values (10, 'rw@nyu.edu', '2023-10-10', '10:00:00', 1250.00, 'Debit', 1111222233334444, '2030-01-01', 'Rosie', 'Wang', 'rw@nyu.edu');

insert into Ticket values (20, 'B9102', '2023-03-10', '10:04:50', 'Jet Blue', 'A380Plane2');
insert into Purchase values (20, 'sm@nyu.edu', '2023-01-10', '03:00:00', 982.30, 'Credit', 4444333322221111, '2030-02-02', 'Sejuti', 'Mannan', 'hello@nyu.edu');


insert into Ticket values (001, 'B00008', '2023-11-08', '09:00:00', 'Jet Blue', 'testPlane');
insert into Ticket values (002, 'B00008', '2023-11-08', '09:00:00', 'Jet Blue', 'testPlane');
insert into Ticket values (003, 'B00008', '2023-11-08', '09:00:00', 'Jet Blue', 'testPlane');
insert into Ticket values (004, 'B00008', '2023-11-08', '09:00:00', 'Jet Blue', 'testPlane');
insert into Ticket values (004, 'B00008', '2023-11-08', '09:00:00', 'Jet Blue', 'testPlane');

insert into Ticket values (21, 'PVGJFK', '2023-12-15', '16:45:00', 'Jet Blue', 'A380Plane2');
insert into Purchase values (21, 'sc@nyu.edu', '2023-10-10', '10:00:00', 1250.00, 'Debit', 1111222233334444, '2030-01-01', 'Selena', 'Cheung', 'sc@nyu.edu');

-- Insert Had
insert into Had values ('B12345', '2023-11-08', '09:00:00', 'Jet Blue', 'A380Plane1', 'rw@nyu.edu', 5, 'comment1');
insert into Had values ('B12345', '2023-11-08', '09:00:00', 'Jet Blue', 'A380Plane1', 'sc@nyu.edu', 5, 'very nice flight');

-- Insert Had
insert into Had values ('B12345', '2023-11-08', '09:00:00', 'Jet Blue', 'A380Plane1', 'sm@nyu.edu', 5, 'comment1');

-- Insert Purchase (Sejuti)
INSERT INTO Ticket (ticket_id, flight_num, departure_date, departure_time, airline_name, airplane_id)
VALUES ('T1', 'B12345', '2023-11-08', '09:00:00', 'Jet Blue', 'A380Plane1');
INSERT INTO Purchase (ticket_id, customer_email, purchase_date, purchase_time, ticket_sold_price, card_type, card_number, expiration_date, first_name, last_name, email)
VALUES ('T1', 'sm@nyu.edu','2023-12-04', '02:00:00', 250.75, 'Credit', '6011834050123', '2027-01-01', 'Sejuti', 'Mannan', 'sm@nyu.edu');

INSERT INTO Ticket (ticket_id, flight_num, departure_date, departure_time, airline_name, airplane_id)
VALUES ('T2', 'B12345', '2023-11-08', '9:00:00', 'Jet Blue', 'A380Plane1');
INSERT INTO Purchase (ticket_id, customer_email, purchase_date, purchase_time, ticket_sold_price, card_type, card_number, expiration_date, first_name, last_name, email)
VALUES ('T2', 'sm@nyu.edu','2023-11-11', '03:00:00', 400.00, 'Credit', '454792390243', '2029-06-27', 'Sejuti', 'Mannan', 'sm@nyu.edu');




-- Add another airline
INSERT INTO Airline (airline_name) VALUES ('NewAirline');

-- Add another airport
INSERT INTO Airport (code, airport_name, city, country, num_terminals, airport_type)
VALUES ('XYZ', 'New Airport', 'Cityville', 'Countryland', 2, 'International');

-- Associate the new airline with the new airport
INSERT INTO At (airline_name, code) VALUES ('NewAirline', 'XYZ');

-- Add another airplane
INSERT INTO Airplane (airplane_id, airline_name, num_seats, manufacturing_company, model_num, manufacturing_date)
VALUES ('ABC123', 'NewAirline', 150, 'ManufacturerX', 'ModelY', '2022-01-01');

-- Add another flight
INSERT INTO Flight (flight_num, departure_date, departure_time, airline_name, airplane_id, departure_airport, arrival_airport, arrival_date, arrival_time, ticket_base_price, flight_status)
VALUES ('FLT456', '2023-01-15', '12:00:00', 'NewAirline', 'ABC123', 'XYZ', 'DestinationCity', '2023-01-15', '14:00:00', 100.00, 'Scheduled');

-- Add a ticket for the new flight
INSERT INTO Ticket (ticket_id, flight_num, departure_date, departure_time, airline_name, airplane_id)
VALUES ('TICKET789', 'FLT456', '2023-01-15', '12:00:00', 'NewAirline', 'ABC123');
INSERT INTO Ticket (ticket_id, flight_num, departure_date, departure_time, airline_name, airplane_id)
VALUES 
    ('TICKET001', 'FLT456', '2023-09-16', '12:00:00', 'NewAirline', 'ABC123'),
    ('TICKET002', 'FLT456', '2023-10-17', '12:00:00', 'NewAirline', 'ABC123'),
    ('TICKET003', 'FLT456', '2023-11-18', '12:00:00', 'NewAirline', 'ABC123');

-- Add a purchase for the new ticket
INSERT INTO Purchase (ticket_id, customer_email, purchase_date, purchase_time, ticket_sold_price, card_type, card_number, expiration_date, first_name, last_name, email)
VALUES ('TICKET789', 'rw@nyu.edu', '2023-01-15', '12:30:00', 100.00, 'Debit', '1234567890123456', '2025-01-01', 'John', 'Doe', 'customer@example.com');
INSERT INTO Purchase (ticket_id, customer_email, purchase_date, purchase_time, ticket_sold_price, card_type, card_number, expiration_date, first_name, last_name, email)
VALUES 
    ('TICKET001', 'rw@nyu.edu', '2023-10-15', '12:30:00', 100.00, 'Debit', '1111222233334444', '2025-01-01', 'Alice', 'Smith', 'customer1@example.com'),
    ('TICKET002', 'rw@nyu.edu', '2023-11-15', '12:45:00', 100.00, 'Credit', '5555666677778888', '2025-01-01', 'Bob', 'Johnson', 'customer2@example.com'),
    ('TICKET003', 'rw@nyu.edu', '2023-09-15', '13:00:00', 100.00, 'Debit', '9999000011112222', '2025-01-01', 'Charlie', 'Brown', 'customer3@example.com');

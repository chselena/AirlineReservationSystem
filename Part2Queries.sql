-- Show all the future flights in the system
Select *
From Flight
Where departure_date > CURRENT_DATE() or (departure_date = CURRENT_DATE() and departure_time > CURRENT_TIME());

-- Show all of the delayed flights in the system
Select *
From Flight
Where flight_status = "delayed";

-- Show the customer names who bought the tickets
Select customer.first_name, customer.last_name
From purchase natural join customer 
 
-- Show all the airplanes owned by the airline Jet Blue
Select *
From Airplane
Where airline_name = "Jet Blue";

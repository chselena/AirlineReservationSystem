create table Airline (
    airline_name            varchar(20),
    primary key(airline_name)
);

create table Airport (
    code                    varchar(3),
    airport_name            varchar(50),
    city                    varchar(20),
    country                 varchar(20),
    num_terminals           numeric(2,0),
    airport_type            varchar(20),
    primary key(code)
);

create table At (
    airline_name            varchar(20),
    code                    varchar(3),
    primary key(airline_name, code),
    foreign key(airline_name) references Airline(airline_name),
    foreign key(code) references Airport(code)
);

create table Airplane (
    airplane_id             varchar(20),
    airline_name            varchar(20),
    num_seats               numeric(3,0),
    manufacturing_company   varchar(20),
    model_num               varchar(20),
    manufacturing_date      date,
    primary key(airplane_id, airline_name), 
    foreign key(airline_name) references Airline(airline_name)
);

create table Maintenance_period (
    airline_name            varchar(20),
    airplane_id             varchar(20),
    start_date              date,
    end_date                date,
    start_time              time,
    end_time                time,
    primary key(airline_name, airplane_id, start_date, end_date, start_time, end_time),
    foreign key(airline_name, airplane_id) references airplane(airline_name, airplane_id)
);

create table Flight (
    flight_num          varchar(6),
    departure_date      date,
    departure_time      time,
    airline_name        varchar(20),
    airplane_id         varchar(20),
    departure_airport   varchar(20),
    arrival_airport     varchar(20),
    arrival_date        date,
    arrival_time        time,
    ticket_base_price   numeric(7,2),
    flight_status       varchar(20),
    primary key (flight_num, departure_date, departure_time, airline_name, airplane_id),
    foreign key (airline_name) references airline(airline_name),
    foreign key (airplane_id) references airplane(airplane_id)
);

create table Customer (
    customer_email      varchar(100),
    first_name          varchar(20),
    last_name           varchar(20),
    password            varchar(50),
    building_num        numeric(2,0),
    street_name         varchar(20),
    apt_num             varchar(5),
    city                varchar(20),
    state               varchar(20),
    zip_code            varchar(10),
    passport_num        varchar(10),
    passport_expiration date,
    passport_country    varchar(20),
    date_of_birth       date,
    primary key(customer_email)
);

create table Customer_contact (
    customer_email      varchar(100),
    contact_phone       varchar(15),
    primary key(customer_email, contact_phone),
    foreign key(customer_email) references Customer(customer_email)
);


create table Had (
    flight_num          varchar(6),
    departure_date      date,
    departure_time      time,
    airline_name        varchar(20),
    airplane_id         varchar(20),
    customer_email      varchar(100),
    rate                numeric(1,0),
    comment             varchar(200),
    primary key(flight_num, departure_date, departure_time, airline_name, airplane_id, customer_email),
    foreign key(flight_num, departure_date, departure_time, airline_name, airplane_id) references flight(flight_num, departure_date, departure_time, airline_name, airplane_id),
    foreign key(customer_email) references customer(customer_email)
);

create table Ticket (
    ticket_id           varchar(20),
    flight_num          varchar(6),
    departure_date      date,
    departure_time      time,
    airline_name        varchar(20),
    airplane_id         varchar(20),
    primary key(ticket_id),
    foreign key(flight_num, departure_date, departure_time, airline_name, airplane_id) references flight(flight_num, departure_date, departure_time, airline_name, airplane_id)
);

create table Purchase (
    ticket_id           varchar(20),
    customer_email      varchar(100),
    purchase_date       date,
    purchase_time       time,
    ticket_sold_price   numeric(7,2),
    card_type           varchar(15),
    card_number         numeric(16,0),
    expiration_date     date,
    first_name          varchar(20),
    last_name           varchar(20),
    email               varchar(100),
    primary key(ticket_id),
    foreign key(ticket_id) references ticket(ticket_id),
    foreign key(customer_email) references customer(customer_email)
);

create table Airline_Staff (
    staff_username          varchar(20),
    airline_name            varchar(20) NULL,
    staff_password          varchar(50),
    staff_firstname         varchar(20),
    staff_lastname          varchar(20),
    staff_dob               date,
    primary key(staff_username),
    foreign key(airline_name) references airline(airline_name)
);

create table Airline_Staff_Email(
    staff_username          varchar(20),
    staff_email             varchar(20),
    primary key(staff_username, staff_email),
    foreign key(staff_username) references Airline_Staff(staff_username)
);

create table Airline_Staff_Phone (
    staff_username          varchar(20),
    staff_phone_number      varchar(15),
    primary key(staff_username, staff_phone_number),
    foreign key(staff_username) references Airline_Staff(staff_username)
);
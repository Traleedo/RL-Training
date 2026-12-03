PRAGMA foreign_keys=OFF;
CREATE TABLE albums
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(160)  NOT NULL,
    artist_id INTEGER  NOT NULL,
    FOREIGN KEY (artist_id) REFERENCES artists (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (1, 'For Those About To Rock We Salute You', 1);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (2, 'Balls to the Wall', 2);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (3, 'Restless and Wild', 2);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (4, 'Let There Be Rock', 1);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (5, 'Big Ones', 3);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (6, 'Jagged Little Pill', 4);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (7, 'Facelift', 5);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (8, 'Warner 25 Anos', 6);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (9, 'Plays Metallica By Four Cellos', 7);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (10, 'Audioslave', 8);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (11, 'Out Of Exile', 8);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (12, 'BackBeat Soundtrack', 9);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (13, 'The Best Of Billy Cobham', 10);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (14, 'Alcohol Fueled Brewtality Live! [Disc 1]', 11);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (15, 'Alcohol Fueled Brewtality Live! [Disc 2]', 11);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (16, 'Black Sabbath', 12);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (17, 'Black Sabbath Vol. 4 (Remaster)', 12);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (18, 'Body Count', 13);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (19, 'Chemical Wedding', 14);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (20, 'The Best Of Buddy Guy - The Millenium Collection', 15);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (21, 'Prenda Minha', 16);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (22, 'Sozinho Remix Ao Vivo', 16);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (23, 'Minha Historia', 17);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (24, 'Afrociberdelia', 18);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (25, 'Da Lama Ao Caos', 18);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (26, 'Acústico MTV live', 19);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (27, 'Cidade Negra - Hits', 19);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (28, 'Na Pista', 20);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (29, 'Axé Bahia 2001', 21);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (30, 'BBC Sessions [Disc 1] live', 22);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (31, 'Bongo Fury', 23);
INSERT INTO "albums" ("id", "title", "artist_id") VALUES (32, 'Carnaval 2001', 21);
CREATE TABLE artists
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120)
);
INSERT INTO "artists" ("id", "name") VALUES (1, 'AC/DC');
INSERT INTO "artists" ("id", "name") VALUES (2, 'Accept');
INSERT INTO "artists" ("id", "name") VALUES (3, 'Aerosmith');
INSERT INTO "artists" ("id", "name") VALUES (4, 'Alanis Morissette');
INSERT INTO "artists" ("id", "name") VALUES (5, 'Alice In Chains');
INSERT INTO "artists" ("id", "name") VALUES (6, 'Antônio Carlos Jobim');
INSERT INTO "artists" ("id", "name") VALUES (7, 'Apocalyptica');
INSERT INTO "artists" ("id", "name") VALUES (8, 'Audioslave');
INSERT INTO "artists" ("id", "name") VALUES (9, 'BackBeat');
INSERT INTO "artists" ("id", "name") VALUES (10, 'Billy Cobham');
INSERT INTO "artists" ("id", "name") VALUES (11, 'Black Label Society');
INSERT INTO "artists" ("id", "name") VALUES (12, 'Black Sabbath');
INSERT INTO "artists" ("id", "name") VALUES (13, 'Body Count');
INSERT INTO "artists" ("id", "name") VALUES (14, 'Bruce Dickinson');
INSERT INTO "artists" ("id", "name") VALUES (15, 'Buddy Guy');
INSERT INTO "artists" ("id", "name") VALUES (16, 'Caetano Veloso');
INSERT INTO "artists" ("id", "name") VALUES (17, 'Chico Buarque');
INSERT INTO "artists" ("id", "name") VALUES (18, 'Chico Science & Nação Zumbi');
INSERT INTO "artists" ("id", "name") VALUES (19, 'Cidade Negra');
INSERT INTO "artists" ("id", "name") VALUES (20, 'Cláudio Zoli');
INSERT INTO "artists" ("id", "name") VALUES (21, 'Various Artists');
INSERT INTO "artists" ("id", "name") VALUES (22, 'Led Zeppelin');
INSERT INTO "artists" ("id", "name") VALUES (23, 'Frank Zappa & Captain Beefheart');
INSERT INTO "artists" ("id", "name") VALUES (24, 'Marcos Valle');
INSERT INTO "artists" ("id", "name") VALUES (25, 'Milton Nascimento & Bebeto');
INSERT INTO "artists" ("id", "name") VALUES (26, 'Azymuth');
INSERT INTO "artists" ("id", "name") VALUES (27, 'Gilberto Gil');
INSERT INTO "artists" ("id", "name") VALUES (28, 'João Gilberto');
INSERT INTO "artists" ("id", "name") VALUES (29, 'Bebel Gilberto');
INSERT INTO "artists" ("id", "name") VALUES (30, 'Jorge Vercilo');
INSERT INTO "artists" ("id", "name") VALUES (31, 'Baby Consuelo');
INSERT INTO "artists" ("id", "name") VALUES (32, 'Ney Matogrosso');
CREATE TABLE customers
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name VARCHAR(40)  NOT NULL,
    last_name VARCHAR(20)  NOT NULL,
    company VARCHAR(80),
    address VARCHAR(70),
    city VARCHAR(40),
    state VARCHAR(40),
    country VARCHAR(40),
    postal_code VARCHAR(10),
    phone VARCHAR(24),
    fax VARCHAR(24),
    email VARCHAR(60)  NOT NULL,
    support_rep_id INTEGER,
    FOREIGN KEY (support_rep_id) REFERENCES employees (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (1, 'Luís', 'Gonçalves', 'Embraer - Empresa Brasileira de Aeronáutica S.A.', 'Av. Brigadeiro Faria Lima, 2170', 'São José dos Campos', 'SP', 'Brazil', '12227-000', '+55 (12) 3923-5555', '+55 (12) 3923-5566', 'luisg@embraer.com.br', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (2, 'Leonie', 'Köhler', NULL, 'Theodor-Heuss-Straße 34', 'Stuttgart', NULL, 'Germany', '70174', '+49 0711 2842222', NULL, 'leonekohler@surfeu.de', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (3, 'François', 'Tremblay', NULL, '1498 rue Bélanger', 'Montréal', 'QC', 'Canada', 'H2G 1A7', '+1 (514) 721-4711', NULL, 'ftremblay@gmail.com', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (4, 'Bjørn', 'Hansen', NULL, 'Ullevålsveien 14', 'Oslo', NULL, 'Norway', '0171', '+47 22 44 22 22', NULL, 'bjorn.hansen@yahoo.no', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (5, 'František', 'Wichterlová', 'JetBrains s.r.o.', 'Klanova 9/506', 'Prague', NULL, 'Czech Republic', '14700', '+420 2 4172 5555', '+420 2 4172 5555', 'frantisekw@jetbrains.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (6, 'Helena', 'Holý', NULL, 'Rilská 3174/6', 'Prague', NULL, 'Czech Republic', '14300', '+420 2 4177 0449', NULL, 'hholy@gmail.com', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (7, 'Astrid', 'Gruber', NULL, 'Rotenturmstraße 4, 1010 Innere Stadt', 'Vienne', NULL, 'Austria', '1010', '+43 01 5134505', NULL, 'astrid.gruber@apple.at', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (8, 'Daan', 'Peeters', NULL, 'Grétrystraat 63', 'Brussels', NULL, 'Belgium', '1000', '+32 02 219 03 03', NULL, 'daan_peeters@apple.be', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (9, 'Kara', 'Nielsen', NULL, 'Sønder Boulevard 51', 'Copenhagen', NULL, 'Denmark', '1720', '+453 3331 9991', NULL, 'kara.nielsen@jubii.dk', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (10, 'Eduardo', 'Martins', 'Woodstock Discos', 'Rua Dr. Falcão Filho, 155', 'São Paulo', 'SP', 'Brazil', '01007-010', '+55 (11) 3033-5446', '+55 (11) 3033-4564', 'eduardo@woodstock.com.br', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (11, 'Alexandre', 'Rocha', 'Banco do Brasil S.A.', 'Av. Paulista, 2022', 'São Paulo', 'SP', 'Brazil', '01310-200', '+55 (11) 3055-3278', '+55 (11) 3055-8131', 'alero@uol.com.br', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (12, 'Roberto', 'Almeida', 'Riotur', 'Praça Pio X, 119', 'Rio de Janeiro', 'RJ', 'Brazil', '20040-020', '+55 (21) 2271-7000', '+55 (21) 2271-7070', 'roberto.almeida@riotur.gov.br', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (13, 'Fernanda', 'Ramos', NULL, 'Qe 7 Bloco G', 'Brasília', 'DF', 'Brazil', '71020-677', '+55 (61) 3363-5547', '+55 (61) 3363-7855', 'fernadaramos4@uol.com.br', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (14, 'Mark', 'Philips', 'Telus', '8210 111 ST NW', 'Edmonton', 'AB', 'Canada', 'T6G 2C7', '+1 (780) 434-4554', '+1 (780) 434-5565', 'mphilips12@shaw.ca', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (15, 'Jennifer', 'Peterson', 'Rogers Canada', '700 W Pender Street', 'Vancouver', 'BC', 'Canada', 'V6C 1G8', '+1 (604) 688-2255', '+1 (604) 688-8756', 'jenniferp@rogers.ca', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (16, 'Frank', 'Harris', 'Google Inc.', '1600 Amphitheatre Parkway', 'Mountain View', 'CA', 'USA', '94043-1351', '+1 (650) 253-0000', '+1 (650) 253-0000', 'fharris@google.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (17, 'Jack', 'Smith', 'Microsoft Corporation', '1 Microsoft Way', 'Redmond', 'WA', 'USA', '98052-8300', '+1 (425) 882-8080', '+1 (425) 882-8081', 'jacksmith@microsoft.com', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (18, 'Michelle', 'Brooks', NULL, '627 Broadway', 'New York', 'NY', 'USA', '10012-2612', '+1 (212) 221-3546', '+1 (212) 221-4679', 'michelleb@aol.com', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (19, 'Tim', 'Goyer', 'Apple Inc.', '1 Infinite Loop', 'Cupertino', 'CA', 'USA', '95014', '+1 (408) 996-1010', '+1 (408) 996-1011', 'tgoyer@apple.com', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (20, 'Dan', 'Miller', NULL, '541 Del Medio Avenue', 'Mountain View', 'CA', 'USA', '94040-111', '+1 (650) 644-3358', NULL, 'dmiller@comcast.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (21, 'Kathy', 'Chase', NULL, '801 W 4th Street', 'Reno', 'NV', 'USA', '89503', '+1 (775) 223-7665', NULL, 'kachase@hotmail.com', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (22, 'Heather', 'Leacock', NULL, '120 S Orange Ave', 'Orlando', 'FL', 'USA', '32801', '+1 (407) 999-7788', NULL, 'hleacock@gmail.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (23, 'John', 'Gordon', NULL, '69 Salem Street', 'Boston', 'MA', 'USA', '2113', '+1 (617) 522-1333', NULL, 'johngordon22@yahoo.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (24, 'Frank', 'Ralston', NULL, '162 E Superior Street', 'Chicago', 'IL', 'USA', '60611', '+1 (312) 332-3232', NULL, 'fralston@gmail.com', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (25, 'Victor', 'Stevens', NULL, '319 N. Frances Street', 'Madison', 'WI', 'USA', '53703', '+1 (608) 257-0597', NULL, 'vstevens@yahoo.com', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (26, 'Richard', 'Cunningham', NULL, '2211 W Berry Street', 'Fort Worth', 'TX', 'USA', '76110', '+1 (817) 924-7272', NULL, 'ricunningham@hotmail.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (27, 'Patrick', 'Gray', NULL, '1033 N Park Ave', 'Tucson', 'AZ', 'USA', '85719', '+1 (520) 622-4200', NULL, 'patrick.gray@aol.com', 4);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (28, 'Julia', 'Barnett', NULL, '302 S 700 E', 'Salt Lake City', 'UT', 'USA', '84102', '+1 (801) 531-7272', NULL, 'jubarnett@gmail.com', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (29, 'Robert', 'Brown', NULL, '796 Dundas Street West', 'Toronto', 'ON', 'Canada', 'M6J 1V1', '+1 (416) 363-8888', NULL, 'robbrown@shaw.ca', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (30, 'Edward', 'Francis', NULL, '230 Elgin Street', 'Ottawa', 'ON', 'Canada', 'K2P 1L7', '+1 (613) 234-3322', NULL, 'edfrancis@yachoo.ca', 3);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (31, 'Martha', 'Silk', NULL, '194A Chain Lake Drive', 'Halifax', 'NS', 'Canada', 'B3S 1C5', '+1 (902) 450-0450', NULL, 'marthasilk@gmail.com', 5);
INSERT INTO "customers" ("id", "first_name", "last_name", "company", "address", "city", "state", "country", "postal_code", "phone", "fax", "email", "support_rep_id") VALUES (32, 'Aaron', 'Mitchell', NULL, '696 Osborne Street', 'Winnipeg', 'MB', 'Canada', 'R3L 2B9', '+1 (204) 452-6452', NULL, 'aaronmitchell@yahoo.ca', 4);
CREATE TABLE employees
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    last_name VARCHAR(20)  NOT NULL,
    first_name VARCHAR(20)  NOT NULL,
    title VARCHAR(30),
    reports_to INTEGER,
    birth_date TIMESTAMP,
    hire_date TIMESTAMP,
    address VARCHAR(70),
    city VARCHAR(40),
    state VARCHAR(40),
    country VARCHAR(40),
    postal_code VARCHAR(10),
    phone VARCHAR(24),
    fax VARCHAR(24),
    email VARCHAR(60),
    FOREIGN KEY (reports_to) REFERENCES employees (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (1, 'Adams', 'Andrew', 'General Manager', NULL, '1962-02-18 00:00:00', '2002-08-14 00:00:00', '11120 Jasper Ave NW', 'Edmonton', 'AB', 'Canada', 'T5K 2N1', '+1 (780) 428-9482', '+1 (780) 428-3457', 'andrew@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (2, 'Edwards', 'Nancy', 'Sales Manager', 1, '1958-12-08 00:00:00', '2002-05-01 00:00:00', '825 8 Ave SW', 'Calgary', 'AB', 'Canada', 'T2P 2T3', '+1 (403) 262-3443', '+1 (403) 262-3322', 'nancy@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (3, 'Peacock', 'Jane', 'Sales Support Agent', 2, '1973-08-29 00:00:00', '2002-04-01 00:00:00', '1111 6 Ave SW', 'Calgary', 'AB', 'Canada', 'T2P 5M5', '+1 (403) 262-3443', '+1 (403) 262-6712', 'jane@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (4, 'Park', 'Margaret', 'Sales Support Agent', 2, '1947-09-19 00:00:00', '2003-05-03 00:00:00', '683 10 Street SW', 'Calgary', 'AB', 'Canada', 'T2P 5G3', '+1 (403) 263-4423', '+1 (403) 263-4289', 'margaret@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (5, 'Johnson', 'Steve', 'Sales Support Agent', 2, '1965-03-03 00:00:00', '2003-10-17 00:00:00', '7727B 41 Ave', 'Calgary', 'AB', 'Canada', 'T3B 1Y7', '1 (780) 836-9987', '1 (780) 836-9543', 'steve@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (6, 'Mitchell', 'Michael', 'IT Manager', 1, '1973-07-01 00:00:00', '2003-10-17 00:00:00', '5827 Bowness Road NW', 'Calgary', 'AB', 'Canada', 'T3B 0C5', '+1 (403) 246-9887', '+1 (403) 246-9899', 'michael@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (7, 'King', 'Robert', 'IT Staff', 6, '1970-05-29 00:00:00', '2004-01-02 00:00:00', '590 Columbia Boulevard West', 'Lethbridge', 'AB', 'Canada', 'T1K 5N8', '+1 (403) 456-9986', '+1 (403) 456-8485', 'robert@chinookcorp.com');
INSERT INTO "employees" ("id", "last_name", "first_name", "title", "reports_to", "birth_date", "hire_date", "address", "city", "state", "country", "postal_code", "phone", "fax", "email") VALUES (8, 'Callahan', 'Laura', 'IT Staff', 6, '1968-01-09 00:00:00', '2004-03-04 00:00:00', '923 7 ST NW', 'Lethbridge', 'AB', 'Canada', 'T1H 1Y8', '+1 (403) 467-3351', '+1 (403) 467-8772', 'laura@chinookcorp.com');
CREATE TABLE genres
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120)
);
INSERT INTO "genres" ("id", "name") VALUES (1, 'Rock');
INSERT INTO "genres" ("id", "name") VALUES (2, 'Jazz');
INSERT INTO "genres" ("id", "name") VALUES (3, 'Metal');
INSERT INTO "genres" ("id", "name") VALUES (4, 'Alternative & Punk');
INSERT INTO "genres" ("id", "name") VALUES (5, 'Rock And Roll');
INSERT INTO "genres" ("id", "name") VALUES (6, 'Blues');
INSERT INTO "genres" ("id", "name") VALUES (7, 'Latin');
INSERT INTO "genres" ("id", "name") VALUES (8, 'Reggae');
INSERT INTO "genres" ("id", "name") VALUES (9, 'Pop');
INSERT INTO "genres" ("id", "name") VALUES (10, 'Soundtrack');
INSERT INTO "genres" ("id", "name") VALUES (11, 'Bossa Nova');
INSERT INTO "genres" ("id", "name") VALUES (12, 'Easy Listening');
INSERT INTO "genres" ("id", "name") VALUES (13, 'Heavy Metal');
INSERT INTO "genres" ("id", "name") VALUES (14, 'R&B/Soul');
INSERT INTO "genres" ("id", "name") VALUES (15, 'Electronica/Dance');
INSERT INTO "genres" ("id", "name") VALUES (16, 'World');
INSERT INTO "genres" ("id", "name") VALUES (17, 'Hip Hop/Rap');
INSERT INTO "genres" ("id", "name") VALUES (18, 'Science Fiction');
INSERT INTO "genres" ("id", "name") VALUES (19, 'TV Shows');
INSERT INTO "genres" ("id", "name") VALUES (20, 'Sci Fi & Fantasy');
INSERT INTO "genres" ("id", "name") VALUES (21, 'Drama');
INSERT INTO "genres" ("id", "name") VALUES (22, 'Comedy');
INSERT INTO "genres" ("id", "name") VALUES (23, 'Alternative');
INSERT INTO "genres" ("id", "name") VALUES (24, 'Classical');
INSERT INTO "genres" ("id", "name") VALUES (25, 'Opera');
CREATE TABLE invoice_lines
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER  NOT NULL,
    track_id INTEGER  NOT NULL,
    unit_price NUMERIC(10,2)  NOT NULL,
    quantity INTEGER  NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES invoices (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
    FOREIGN KEY (track_id) REFERENCES tracks (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (1, 1, 2, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (2, 1, 4, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (3, 2, 6, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (4, 2, 8, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (5, 2, 10, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (6, 2, 12, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (7, 3, 16, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (8, 3, 20, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (9, 3, 24, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (10, 3, 28, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (11, 3, 32, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (12, 3, 36, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (13, 4, 42, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (14, 4, 48, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (15, 4, 54, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (16, 4, 60, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (17, 4, 66, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (18, 4, 72, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (19, 4, 78, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (20, 4, 84, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (21, 4, 90, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (22, 5, 99, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (23, 5, 108, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (24, 5, 117, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (25, 5, 126, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (26, 5, 135, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (27, 5, 144, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (28, 5, 153, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (29, 5, 162, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (30, 5, 171, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (31, 5, 180, 0.99, 1);
INSERT INTO "invoice_lines" ("id", "invoice_id", "track_id", "unit_price", "quantity") VALUES (32, 5, 189, 0.99, 1);
CREATE TABLE invoices
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER  NOT NULL,
    invoice_date TIMESTAMP  NOT NULL,
    billing_address VARCHAR(70),
    billing_city VARCHAR(40),
    billing_state VARCHAR(40),
    billing_country VARCHAR(40),
    billing_postal_code VARCHAR(10),
    total NUMERIC(10,2)  NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (1, 2, '2007-01-01 00:00:00', 'Theodor-Heuss-Straße 34', 'Stuttgart', NULL, 'Germany', '70174', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (2, 4, '2007-01-02 00:00:00', 'Ullevålsveien 14', 'Oslo', NULL, 'Norway', '0171', 3.96);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (3, 8, '2007-01-03 00:00:00', 'Grétrystraat 63', 'Brussels', NULL, 'Belgium', '1000', 5.94);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (4, 14, '2007-01-06 00:00:00', '8210 111 ST NW', 'Edmonton', 'AB', 'Canada', 'T6G 2C7', 8.91);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (5, 23, '2007-01-11 00:00:00', '69 Salem Street', 'Boston', 'MA', 'USA', '2113', 13.86);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (6, 37, '2007-01-19 00:00:00', 'Berger Straße 10', 'Frankfurt', NULL, 'Germany', '60316', 0.99);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (7, 38, '2007-02-01 00:00:00', 'Barbarossastraße 19', 'Berlin', NULL, 'Germany', '10779', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (8, 40, '2007-02-01 00:00:00', '8, Rue Hanovre', 'Paris', NULL, 'France', '75002', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (9, 42, '2007-02-02 00:00:00', '9, Place Louis Barthou', 'Bordeaux', NULL, 'France', '33000', 3.96);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (10, 46, '2007-02-03 00:00:00', '3 Chatham Street', 'Dublin', 'Dublin', 'Ireland', NULL, 5.94);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (11, 52, '2007-02-06 00:00:00', '202 Hoxton Street', 'London', NULL, 'United Kingdom', 'N1 5LH', 8.91);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (12, 2, '2007-02-11 00:00:00', 'Theodor-Heuss-Straße 34', 'Stuttgart', NULL, 'Germany', '70174', 13.86);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (13, 16, '2007-02-19 00:00:00', '1600 Amphitheatre Parkway', 'Mountain View', 'CA', 'USA', '94043-1351', 0.99);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (14, 17, '2007-03-04 00:00:00', '1 Microsoft Way', 'Redmond', 'WA', 'USA', '98052-8300', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (15, 19, '2007-03-04 00:00:00', '1 Infinite Loop', 'Cupertino', 'CA', 'USA', '95014', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (16, 21, '2007-03-05 00:00:00', '801 W 4th Street', 'Reno', 'NV', 'USA', '89503', 3.96);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (17, 25, '2007-03-06 00:00:00', '319 N. Frances Street', 'Madison', 'WI', 'USA', '53703', 5.94);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (18, 31, '2007-03-09 00:00:00', '194A Chain Lake Drive', 'Halifax', 'NS', 'Canada', 'B3S 1C5', 8.91);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (19, 40, '2007-03-14 00:00:00', '8, Rue Hanovre', 'Paris', NULL, 'France', '75002', 13.86);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (20, 54, '2007-03-22 00:00:00', '110 Raeburn Pl', 'Edinburgh ', NULL, 'United Kingdom', 'EH4 1HH', 0.99);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (21, 55, '2007-04-04 00:00:00', '421 Bourke Street', 'Sidney', 'NSW', 'Australia', '2010', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (22, 57, '2007-04-04 00:00:00', 'Calle Lira, 198', 'Santiago', NULL, 'Chile', NULL, 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (23, 59, '2007-04-05 00:00:00', '3,Raj Bhavan Road', 'Bangalore', NULL, 'India', '560001', 3.96);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (24, 4, '2007-04-06 00:00:00', 'Ullevålsveien 14', 'Oslo', NULL, 'Norway', '0171', 5.94);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (25, 10, '2007-04-09 00:00:00', 'Rua Dr. Falcão Filho, 155', 'São Paulo', 'SP', 'Brazil', '01007-010', 8.91);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (26, 19, '2007-04-14 00:00:00', '1 Infinite Loop', 'Cupertino', 'CA', 'USA', '95014', 13.86);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (27, 33, '2007-04-22 00:00:00', '5112 48 Street', 'Yellowknife', 'NT', 'Canada', 'X1A 1N6', 0.99);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (28, 34, '2007-05-05 00:00:00', 'Rua da Assunção 53', 'Lisbon', NULL, 'Portugal', NULL, 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (29, 36, '2007-05-05 00:00:00', 'Tauentzienstraße 8', 'Berlin', NULL, 'Germany', '10789', 1.98);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (30, 38, '2007-05-06 00:00:00', 'Barbarossastraße 19', 'Berlin', NULL, 'Germany', '10779', 3.96);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (31, 42, '2007-05-07 00:00:00', '9, Place Louis Barthou', 'Bordeaux', NULL, 'France', '33000', 5.94);
INSERT INTO "invoices" ("id", "customer_id", "invoice_date", "billing_address", "billing_city", "billing_state", "billing_country", "billing_postal_code", "total") VALUES (32, 48, '2007-05-10 00:00:00', 'Lijnbaansgracht 120bg', 'Amsterdam', 'VV', 'Netherlands', '1016', 8.91);
CREATE TABLE media_types
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120)
);
INSERT INTO "media_types" ("id", "name") VALUES (1, 'MPEG audio file');
INSERT INTO "media_types" ("id", "name") VALUES (2, 'Protected AAC audio file');
INSERT INTO "media_types" ("id", "name") VALUES (3, 'Protected MPEG-4 video file');
INSERT INTO "media_types" ("id", "name") VALUES (4, 'Purchased AAC audio file');
INSERT INTO "media_types" ("id", "name") VALUES (5, 'AAC audio file');
CREATE TABLE playlist_tracks
(
    playlist_id INTEGER  NOT NULL,
    track_id INTEGER  NOT NULL,
    CONSTRAINT PK_PlaylistTrack PRIMARY KEY  (playlist_id, track_id),
    FOREIGN KEY (playlist_id) REFERENCES playlists (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
    FOREIGN KEY (track_id) REFERENCES tracks (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3402);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3389);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3390);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3391);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3392);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3393);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3394);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3395);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3396);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3397);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3398);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3399);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3400);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3401);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3336);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3478);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3375);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3376);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3377);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3378);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3379);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3380);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3381);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3382);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3383);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3384);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3385);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3386);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3387);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3388);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3365);
INSERT INTO "playlist_tracks" ("playlist_id", "track_id") VALUES (1, 3366);
CREATE TABLE playlists
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120)
);
INSERT INTO "playlists" ("id", "name") VALUES (1, 'Music');
INSERT INTO "playlists" ("id", "name") VALUES (2, 'Movies');
INSERT INTO "playlists" ("id", "name") VALUES (3, 'TV Shows');
INSERT INTO "playlists" ("id", "name") VALUES (4, 'Audiobooks');
INSERT INTO "playlists" ("id", "name") VALUES (5, '90’s Music');
INSERT INTO "playlists" ("id", "name") VALUES (6, 'Audiobooks');
INSERT INTO "playlists" ("id", "name") VALUES (7, 'Movies');
INSERT INTO "playlists" ("id", "name") VALUES (8, 'Music');
INSERT INTO "playlists" ("id", "name") VALUES (9, 'Music Videos');
INSERT INTO "playlists" ("id", "name") VALUES (10, 'TV Shows');
INSERT INTO "playlists" ("id", "name") VALUES (11, 'Brazilian Music');
INSERT INTO "playlists" ("id", "name") VALUES (12, 'Classical');
INSERT INTO "playlists" ("id", "name") VALUES (13, 'Classical 101 - Deep Cuts');
INSERT INTO "playlists" ("id", "name") VALUES (14, 'Classical 101 - Next Steps');
INSERT INTO "playlists" ("id", "name") VALUES (15, 'Classical 101 - The Basics');
INSERT INTO "playlists" ("id", "name") VALUES (16, 'Grunge');
INSERT INTO "playlists" ("id", "name") VALUES (17, 'Heavy Metal Classic');
INSERT INTO "playlists" ("id", "name") VALUES (18, 'On-The-Go 1');
CREATE TABLE tracks
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200)  NOT NULL,
    album_id INTEGER,
    media_type_id INTEGER  NOT NULL,
    genre_id INTEGER,
    composer VARCHAR(220),
    milliseconds INTEGER  NOT NULL,
    bytes INTEGER,
    unit_price NUMERIC(10,2)  NOT NULL,
    FOREIGN KEY (album_id) REFERENCES albums (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
    FOREIGN KEY (genre_id) REFERENCES genres (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
    FOREIGN KEY (media_type_id) REFERENCES media_types (id)
    ON DELETE NO ACTION ON UPDATE NO ACTION
);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (1, 'For Those About To Rock (We Salute You)', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 343719, 11170334, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (2, 'Balls to the Wall', 2, 2, 1, NULL, 342562, 5510424, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (3, 'Fast As a Shark', 3, 2, 1, 'F. Baltes, S. Kaufman, U. Dirkscneider & W. Hoffman', 230619, 3990994, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (4, 'Restless and Wild', 3, 2, 1, 'F. Baltes, R.A. Smith-Diesel, S. Kaufman, U. Dirkscneider & W. Hoffman', 252051, 4331779, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (5, 'Princess of the Dawn', 3, 2, 1, 'Deaffy & R.A. Smith-Diesel', 375418, 6290521, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (6, 'Put The Finger On You', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 205662, 6713451, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (7, "Let's Get It Up", 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 233926, 7636561, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (8, 'Inject The Venom', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 210834, 6852860, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (9, 'Snowballed', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 203102, 6599424, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (10, 'Evil Walks', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 263497, 8611245, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (11, 'C.O.D.', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 199836, 6566314, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (12, 'Breaking The Rules', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 263288, 8596840, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (13, 'Night Of The Long Knives', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 205688, 6706347, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (14, 'Spellbound', 1, 1, 1, 'Angus Young, Malcolm Young, Brian Johnson', 270863, 8817038, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (15, 'Go Down', 4, 1, 1, 'AC/DC', 331180, 10847611, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (16, 'Dog Eat Dog', 4, 1, 1, 'AC/DC', 215196, 7032162, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (17, 'Let There Be Rock', 4, 1, 1, 'AC/DC', 366654, 12021261, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (18, 'Bad Boy Boogie', 4, 1, 1, 'AC/DC', 267728, 8776140, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (19, 'Problem Child', 4, 1, 1, 'AC/DC', 325041, 10617116, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (20, 'Overdose', 4, 1, 1, 'AC/DC', 369319, 12066294, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (21, "Hell Ain't A Bad Place To Be", 4, 1, 1, 'AC/DC', 254380, 8331286, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (22, 'Whole Lotta Rosie', 4, 1, 1, 'AC/DC', 323761, 10547154, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (23, 'Walk On Water', 5, 1, 1, 'Steven Tyler, Joe Perry, Jack Blades, Tommy Shaw', 295680, 9719579, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (24, 'Love In An Elevator', 5, 1, 1, 'Steven Tyler, Joe Perry', 321828, 10552051, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (25, 'Rag Doll', 5, 1, 1, 'Steven Tyler, Joe Perry, Jim Vallance, Holly Knight', 264698, 8675345, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (26, 'What It Takes', 5, 1, 1, 'Steven Tyler, Joe Perry, Desmond Child', 310622, 10144730, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (27, 'Dude (Looks Like A Lady)', 5, 1, 1, 'Steven Tyler, Joe Perry, Desmond Child', 264855, 8679940, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (28, "Janie's Got A Gun", 5, 1, 1, 'Steven Tyler, Tom Hamilton', 330736, 10869391, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (29, "Cryin'", 5, 1, 1, 'Steven Tyler, Joe Perry, Taylor Rhodes', 309263, 10056995, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (30, 'Amazing', 5, 1, 1, 'Steven Tyler, Richie Supa', 356519, 11616195, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (31, 'Blind Man', 5, 1, 1, 'Steven Tyler, Joe Perry, Taylor Rhodes', 240718, 7877453, 0.99);
INSERT INTO "tracks" ("id", "name", "album_id", "media_type_id", "genre_id", "composer", "milliseconds", "bytes", "unit_price") VALUES (32, 'Deuces Are Wild', 5, 1, 1, 'Steven Tyler, Jim Vallance', 215875, 7074167, 0.99);
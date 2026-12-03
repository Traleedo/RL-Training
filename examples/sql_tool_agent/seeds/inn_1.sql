PRAGMA foreign_keys=OFF;
CREATE TABLE "Reservations" ( 
	"Code" INTEGER PRIMARY KEY, 
	"Room" TEXT, 
	"CheckIn" TEXT, 
	"CheckOut" TEXT, 
	"Rate" REAL, 
	"LastName" TEXT, 
	"FirstName" TEXT, 
	"Adults" INTEGER, 
	"Kids" INTEGER,
	FOREIGN KEY (Room) REFERENCES Rooms(RoomId)
);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10105, 'HBB', '23-OCT-10', '25-OCT-10', 100.0, 'SELBIG', 'CONRAD', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10183, 'IBD', '19-SEP-10', '20-SEP-10', 150.0, 'GABLER', 'DOLLIE', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10449, 'RND', '30-SEP-10', '01-OCT-10', 150.0, 'KLESS', 'NELSON', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10489, 'AOB', '02-FEB-10', '05-FEB-10', 218.75, 'CARISTO', 'MARKITA', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10500, 'HBB', '11-AUG-10', '12-AUG-10', 90.0, 'YESSIOS', 'ANNIS', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10574, 'FNA', '26-NOV-10', '03-DEC-10', 287.5, 'SWEAZY', 'ROY', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10984, 'AOB', '28-DEC-10', '01-JAN-11', 201.25, 'ZULLO', 'WILLY', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (10990, 'CAS', '21-SEP-10', '27-SEP-10', 175.0, 'TRACHSEL', 'DAMIEN', 1, 3);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (11631, 'FNA', '10-APR-10', '12-APR-10', 312.5, 'ESPINO', 'MARCELINA', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (11645, 'IBD', '13-MAY-10', '19-MAY-10', 135.0, 'SWAIT', 'DAN', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (11703, 'IBD', '10-SEP-10', '11-SEP-10', 172.5, 'HAVIS', 'SHERILYN', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (11718, 'CAS', '18-MAR-10', '19-MAR-10', 157.5, 'GLIWSKI', 'DAN', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (11857, 'IBD', '27-OCT-10', '29-OCT-10', 187.5, 'HARDINA', 'LORITA', 4, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (11996, 'IBS', '14-SEP-10', '16-SEP-10', 187.5, 'BURBANK', 'ROBERT', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (12085, 'IBD', '04-SEP-10', '08-SEP-10', 135.0, 'GLASGLOW', 'EMMANUEL', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (12138, 'IBS', '28-FEB-10', '05-MAR-10', 150.0, 'SHARIAT', 'JARRED', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (12142, 'RTE', '13-AUG-10', '23-AUG-10', 175.0, 'JUNOR', 'LENNY', 3, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (12258, 'AOB', '23-APR-10', '27-APR-10', 175.0, 'KANNEL', 'RODGER', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (12631, 'CAS', '24-APR-10', '26-APR-10', 175.0, 'ONEEL', 'PASQUALE', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (12686, 'HBB', '22-JUL-10', '25-JUL-10', 85.0, 'GROWNEY', 'MELVIN', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (13058, 'AOB', '17-AUG-10', '18-AUG-10', 157.5, 'ABATIELL', 'CATHRYN', 1, 2);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (13136, 'IBD', '16-APR-10', '17-APR-10', 187.5, 'FEYLER', 'EMILIA', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (13192, 'CAS', '08-MAY-10', '15-MAY-10', 175.0, 'MCCORVEY', 'JESUS', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (13205, 'FNA', '14-MAR-10', '18-MAR-10', 250.0, 'VANDOREN', 'MAJOR', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (13972, 'TAA', '22-FEB-10', '25-FEB-10', 67.5, 'DAYA', 'COREY', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14001, 'IBS', '11-MAY-10', '12-MAY-10', 187.5, 'COSTON', 'LANNY', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14149, 'IBD', '20-SEP-10', '22-SEP-10', 150.0, 'HOULIHAN', 'LEVI', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14226, 'IBD', '11-JAN-10', '12-JAN-10', 150.0, 'SCHOENHUT', 'VERNICE', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14273, 'MWC', '28-MAY-10', '30-MAY-10', 125.0, 'STARE', 'ELIJAH', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14447, 'RTE', '14-MAR-10', '18-MAR-10', 201.25, 'MAASCH', 'CHARISSA', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14644, 'CAS', '23-APR-10', '24-APR-10', 148.75, 'VOLANTE', 'EMERY', 4, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14678, 'IBD', '28-JAN-10', '30-JAN-10', 150.0, 'SATERFIELD', 'FRANCISCO', 3, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14834, 'FNA', '07-FEB-10', '13-FEB-10', 225.0, 'WITTROCK', 'DEBBIE', 1, 2);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14845, 'RND', '27-SEP-10', '30-SEP-10', 150.0, 'ROTCH', 'FLORIDA', 1, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14896, 'RTE', '04-JUL-10', '06-JUL-10', 148.75, 'KUDRON', 'CATHERIN', 1, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (14940, 'AOB', '01-JUN-10', '12-JUN-10', 175.0, 'BISHOFF', 'ISREAL', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (15059, 'CAS', '31-AUG-10', '07-SEP-10', 157.5, 'LERCH', 'NICKY', 3, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (15192, 'RTE', '22-SEP-10', '23-SEP-10', 175.0, 'JEFFRYES', 'DANILO', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (15428, 'RTE', '25-SEP-10', '27-SEP-10', 175.0, 'BROOKSHEAR', 'NAPOLEON', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (15534, 'RND', '28-AUG-10', '01-SEP-10', 150.0, 'GAUD', 'REINALDO', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (15733, 'IBS', '11-FEB-10', '13-FEB-10', 172.5, 'BEALLE', 'RASHAD', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (15870, 'AOB', '15-FEB-10', '19-FEB-10', 175.0, 'CORIATY', 'BERTA', 1, 3);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (16061, 'FNA', '11-SEP-10', '14-SEP-10', 312.5, 'ENDLER', 'ODIS', 2, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (16136, 'MWC', '09-JUL-10', '12-JUL-10', 143.75, 'FERENCE', 'MORGAN', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (16234, 'CAS', '15-NOV-10', '16-NOV-10', 157.5, 'GRABILL', 'JULEE', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (16693, 'TAA', '17-OCT-10', '18-OCT-10', 67.5, 'ASHCROFT', 'RONALD', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (16748, 'RND', '21-FEB-10', '23-FEB-10', 135.0, 'KLIMKO', 'DONTE', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (16933, 'IBS', '01-APR-10', '03-APR-10', 150.0, 'NORSWORTHY', 'AUBREY', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17222, 'IBD', '28-JUL-10', '07-AUG-10', 150.0, 'BOHMAN', 'LAYNE', 1, 3);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17265, 'AOB', '01-JAN-10', '06-JAN-10', 175.0, 'HENLY', 'RUPERT', 4, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17270, 'AOB', '20-AUG-10', '23-AUG-10', 175.0, 'RELLIHAN', 'COURTNEY', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17338, 'FNA', '04-JUL-10', '05-JUL-10', 287.5, 'RUBY', 'QUENTIN', 2, 2);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17344, 'AOB', '25-MAY-10', '26-MAY-10', 218.75, 'GALOW', 'RICKEY', 1, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17405, 'IBD', '02-OCT-10', '03-OCT-10', 127.5, 'KESTER', 'KIZZY', 3, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17480, 'RTE', '22-DEC-10', '28-DEC-10', 157.5, 'DEBARDELABEN', 'NELL', 3, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17672, 'HBB', '21-DEC-10', '22-DEC-10', 90.0, 'DECHELLIS', 'AARON', 1, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (17955, 'AOB', '05-MAY-10', '09-MAY-10', 201.25, 'PANARELLO', 'TODD', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18019, 'HBB', '03-MAY-10', '05-MAY-10', 115.0, 'ARNDELL', 'JEFFEREY', 1, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18311, 'MWC', '27-JUL-10', '31-JUL-10', 125.0, 'LUEDKE', 'BRYNN', 1, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18398, 'RTE', '23-AUG-10', '24-AUG-10', 175.0, 'PARAGAS', 'ALVIN', 1, 1);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18465, 'AOB', '30-JUN-10', '07-JUL-10', 175.0, 'KRIEGH', 'AMADO', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18822, 'RND', '12-JUN-10', '14-JUN-10', 150.0, 'NORN', 'GARLAND', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18834, 'AOB', '08-DEC-10', '10-DEC-10', 148.75, 'DUCHARME', 'MIGUELINA', 2, 0);
INSERT INTO "Reservations" ("Code", "Room", "CheckIn", "CheckOut", "Rate", "LastName", "FirstName", "Adults", "Kids") VALUES (18900, 'IBS', '03-APR-10', '05-APR-10', 172.5, 'LAURY', 'EMILY', 2, 0);
CREATE TABLE "Rooms" ( 
	"RoomId" TEXT PRIMARY KEY,
	"roomName" TEXT, 
	"beds" INTEGER, 
	"bedType" TEXT, 
	"maxOccupancy" INTEGER, 
	"basePrice" INTEGER, 
	"decor" TEXT

);
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('RND', 'Recluse and defiance', 1, 'King', 2, 150, 'modern');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('IBS', 'Interim but salutary', 1, 'King', 2, 150, 'traditional');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('AOB', 'Abscond or bolster', 2, 'Queen', 4, 175, 'traditional');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('MWC', 'Mendicant with cryptic', 2, 'Double', 4, 125, 'modern');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('HBB', 'Harbinger but bequest', 1, 'Queen', 2, 100, 'modern');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('IBD', 'Immutable before decorum', 2, 'Queen', 4, 150, 'rustic');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('TAA', 'Thrift and accolade', 1, 'Double', 2, 75, 'modern');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('CAS', 'Convoke and sanguine', 2, 'King', 4, 175, 'traditional');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('RTE', 'Riddle to exculpate', 2, 'Queen', 4, 175, 'rustic');
INSERT INTO "Rooms" ("RoomId", "roomName", "beds", "bedType", "maxOccupancy", "basePrice", "decor") VALUES ('FNA', 'Frugal not apropos', 2, 'King', 4, 250, 'traditional');
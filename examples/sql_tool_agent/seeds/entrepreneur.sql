PRAGMA foreign_keys=OFF;
CREATE TABLE "entrepreneur" (
"Entrepreneur_ID" int,
"People_ID" int,
"Company" text,
"Money_Requested" real,
"Investor" text,
PRIMARY KEY ("Entrepreneur_ID"),
FOREIGN KEY ("People_ID") REFERENCES "people"("People_ID")
);
INSERT INTO "entrepreneur" ("Entrepreneur_ID", "People_ID", "Company", "Money_Requested", "Investor") VALUES (1, 1, 'Umbrolly', 150000.0, 'Duncan Bannatyne');
INSERT INTO "entrepreneur" ("Entrepreneur_ID", "People_ID", "Company", "Money_Requested", "Investor") VALUES (2, 2, 'Grails Ltd', 120000.0, 'Doug Richard');
INSERT INTO "entrepreneur" ("Entrepreneur_ID", "People_ID", "Company", "Money_Requested", "Investor") VALUES (3, 3, 'Le Beanock', 54000.0, 'Rachel Elnaugh');
INSERT INTO "entrepreneur" ("Entrepreneur_ID", "People_ID", "Company", "Money_Requested", "Investor") VALUES (4, 5, 'IV Cam', 50000.0, 'Peter Jones');
INSERT INTO "entrepreneur" ("Entrepreneur_ID", "People_ID", "Company", "Money_Requested", "Investor") VALUES (5, 6, 'Mycorrhizal Systems', 75000.0, 'Simon Woodroffe');
INSERT INTO "entrepreneur" ("Entrepreneur_ID", "People_ID", "Company", "Money_Requested", "Investor") VALUES (6, 8, 'Elizabeth Galton Ltd', 110000.0, 'Duncan Bannatyne');
CREATE TABLE "people" (
"People_ID" int,
"Name" text,
"Height" real,
"Weight" real,
"Date_of_Birth" text,
PRIMARY KEY ("People_ID")
);
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (1, 'Francesco Postiglione', 1.9, 80.0, '1972-04-29');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (2, 'Leonardo Binchi', 1.86, 57.0, '1975-08-27');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (3, 'Fabrizio Buonocore', 1.83, 45.0, '1977-04-28');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (4, 'Marco Gerini', 1.72, 75.0, '1971-08-05');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (5, 'Roberto Calcaterra', 1.75, 67.0, '1972-02-06');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (6, 'Goran Fiorentini', 1.78, 89.0, '1981-11-21');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (7, 'Alberto Angelini', 1.82, 58.0, '1974-09-28');
INSERT INTO "people" ("People_ID", "Name", "Height", "Weight", "Date_of_Birth") VALUES (8, 'Maurizio Felugo', 1.95, 76.0, '1981-03-04');
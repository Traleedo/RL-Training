PRAGMA foreign_keys=OFF;
CREATE TABLE "country" (
"Country_ID" int,
"Name" text,
"Population" int,
"Area" int,
"Languages" text,
PRIMARY KEY ("Country_ID")
);
INSERT INTO "country" ("Country_ID", "Name", "Population", "Area", "Languages") VALUES (1, 'Austria', 8206524, 83871, 'German');
INSERT INTO "country" ("Country_ID", "Name", "Population", "Area", "Languages") VALUES (2, 'Finland', 5261008, 338145, 'Finnish Swedish');
INSERT INTO "country" ("Country_ID", "Name", "Population", "Area", "Languages") VALUES (3, 'Sweden', 9047752, 449964, 'Swedish');
CREATE TABLE "roller_coaster" (
"Roller_Coaster_ID" int,
"Name" text,
"Park" text,
"Country_ID" int,
"Length" real,
"Height" real,
"Speed" text,
"Opened" text,
"Status" text,
PRIMARY KEY ("Roller_Coaster_ID"),
FOREIGN KEY ("Country_ID") REFERENCES `country`("Country_ID")
);
INSERT INTO "roller_coaster" ("Roller_Coaster_ID", "Name", "Park", "Country_ID", "Length", "Height", "Speed", "Opened", "Status") VALUES (1, 'Boardwalk Bullet', 'Kemah Boardwalk', 1, 3236.0, 96.0, '51', 'August 31, 2007', 'Operating');
INSERT INTO "roller_coaster" ("Roller_Coaster_ID", "Name", "Park", "Country_ID", "Length", "Height", "Speed", "Opened", "Status") VALUES (2, 'Dauling Dragon', 'Happy Valley', 1, 3914.0, 105.0, '55', '2012', 'Operating');
INSERT INTO "roller_coaster" ("Roller_Coaster_ID", "Name", "Park", "Country_ID", "Length", "Height", "Speed", "Opened", "Status") VALUES (3, 'Hades 360', 'Mt. Olympus', 1, 4726.0, 136.0, '70', 'May 14, 2005', 'Operating');
INSERT INTO "roller_coaster" ("Roller_Coaster_ID", "Name", "Park", "Country_ID", "Length", "Height", "Speed", "Opened", "Status") VALUES (4, 'Ravine Flyer II', 'Waldameer', 2, 2900.0, 120.0, '57', 'May 17, 2008', 'Operating');
INSERT INTO "roller_coaster" ("Roller_Coaster_ID", "Name", "Park", "Country_ID", "Length", "Height", "Speed", "Opened", "Status") VALUES (5, 'Twister', 'Gröna Lund', 2, 1574.0, 50.0, '37.9', '2011', 'Operating');
INSERT INTO "roller_coaster" ("Roller_Coaster_ID", "Name", "Park", "Country_ID", "Length", "Height", "Speed", "Opened", "Status") VALUES (6, 'The Voyage', 'Holiday World', 3, 6442.0, 163.0, '67', 'May 6, 2006', 'Operating');
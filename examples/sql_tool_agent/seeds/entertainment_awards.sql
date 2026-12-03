PRAGMA foreign_keys=OFF;
CREATE TABLE artwork (
"Artwork_ID" int,
"Type" text,
"Name" text,
PRIMARY KEY ("Artwork_ID")
);
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (1, 'Program Music/Variety Show', 'Indonesian Idol');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (2, 'Program Music/Variety Show', 'I Know');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (3, 'Presenter Music/Variety Show', 'Loving you');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (4, 'Program Music/Variety Show', 'Why');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (5, 'Presenter Music/Variety Show', 'Boys');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (6, 'Program Talent Show', 'Cats');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (7, 'Presenter Talent Show', 'Daniel Mananta');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (8, 'Program Talent Show', 'Martin');
INSERT INTO "artwork" ("Artwork_ID", "Type", "Name") VALUES (9, 'Presenter Talent Show', 'Back Home');
CREATE TABLE "festival_detail" (
"Festival_ID" int,
"Festival_Name" text,
"Chair_Name" text,
"Location" text,
"Year" int,
"Num_of_Audience" int,
PRIMARY KEY ("Festival_ID")
);
INSERT INTO "festival_detail" ("Festival_ID", "Festival_Name", "Chair_Name", "Location", "Year", "Num_of_Audience") VALUES (1, 'Panasonic Awards', 'Raymond Floyd', 'United States', 2006, 152);
INSERT INTO "festival_detail" ("Festival_ID", "Festival_Name", "Chair_Name", "Location", "Year", "Num_of_Audience") VALUES (2, 'Flower Awards', 'Charles Coody', 'United States', 2007, 155);
INSERT INTO "festival_detail" ("Festival_ID", "Festival_Name", "Chair_Name", "Location", "Year", "Num_of_Audience") VALUES (3, 'Cherry Awards', 'Doug Ford', 'United States', 2007, 160);
INSERT INTO "festival_detail" ("Festival_ID", "Festival_Name", "Chair_Name", "Location", "Year", "Num_of_Audience") VALUES (4, 'Gobel Awards', 'Arnold Palmer', 'United States', 2008, 160);
INSERT INTO "festival_detail" ("Festival_ID", "Festival_Name", "Chair_Name", "Location", "Year", "Num_of_Audience") VALUES (5, 'LA Awards', 'Lucy Lu', 'United States', 2010, 161);
CREATE TABLE nomination (
"Artwork_ID" int,
"Festival_ID" int,
"Result" text,
PRIMARY KEY ("Artwork_ID","Festival_ID"),
FOREIGN KEY ("Artwork_ID") REFERENCES `artwork`("Artwork_ID"),
FOREIGN KEY ("Festival_ID") REFERENCES `festival_detail`("Festival_ID")
);
INSERT INTO "nomination" ("Artwork_ID", "Festival_ID", "Result") VALUES (1, 2, 'Nominated');
INSERT INTO "nomination" ("Artwork_ID", "Festival_ID", "Result") VALUES (2, 2, 'Won');
INSERT INTO "nomination" ("Artwork_ID", "Festival_ID", "Result") VALUES (3, 1, 'Nominated');
INSERT INTO "nomination" ("Artwork_ID", "Festival_ID", "Result") VALUES (4, 1, 'Won');
INSERT INTO "nomination" ("Artwork_ID", "Festival_ID", "Result") VALUES (8, 5, 'Nominated');
INSERT INTO "nomination" ("Artwork_ID", "Festival_ID", "Result") VALUES (9, 5, 'Nominated');
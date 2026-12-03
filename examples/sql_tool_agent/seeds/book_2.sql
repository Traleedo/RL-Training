PRAGMA foreign_keys=OFF;
CREATE TABLE "book" (
"Book_ID" int,
"Title" text,
"Issues" real,
"Writer" text,
PRIMARY KEY ("Book_ID")
);
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (1, 'The Black Lamb', 6.0, 'Timothy Truman');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (2, 'Bloody Mary', 4.0, 'Garth Ennis');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (3, 'Bloody Mary : Lady Liberty', 4.0, 'Garth Ennis');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (4, 'BrainBanx', 6.0, 'Elaine Lee');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (5, 'Cyberella', 12.0, 'Howard Chaykin');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (6, 'Dead Corps', 4.0, 'Christopher Hinz');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (7, 'The Dome: Ground Zero', 1.0, 'Dave Gibbons');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (8, 'Gemini Blood', 9.0, 'Christopher Hinz');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (9, "Michael Moorcock's Multiverse", 12.0, 'Michael Moorcock');
INSERT INTO "book" ("Book_ID", "Title", "Issues", "Writer") VALUES (10, "Sheva's War", 5.0, 'Christopher Moeller');
CREATE TABLE "publication" (
"Publication_ID" int,
"Book_ID" int,
"Publisher" text,
"Publication_Date" text,
"Price" real,
PRIMARY KEY ("Publication_ID"),
FOREIGN KEY ("Book_ID") REFERENCES "book"("Book_ID")
);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (1, 1, 'Pearson', 'August 2008', 15000000.0);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (2, 3, 'Thomson Reuters', 'March 2008', 6000000.0);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (3, 4, 'Wiley', 'June 2006', 4100000.0);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (4, 5, 'Wiley', 'October 2005', 3000000.0);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (5, 7, 'Springer Nature', 'August 2008', 3000000.0);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (6, 9, 'Pearson', 'March 2007', 2000000.0);
INSERT INTO "publication" ("Publication_ID", "Book_ID", "Publisher", "Publication_Date", "Price") VALUES (7, 10, 'Bertelsmann', 'April 2007', 2000000.0);
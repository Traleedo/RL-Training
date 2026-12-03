PRAGMA foreign_keys=OFF;
CREATE TABLE "department" (
"Department_ID" int,
"Name" text,
"Creation" text,
"Ranking" int,
"Budget_in_Billions" real,
"Num_Employees" real,
PRIMARY KEY ("Department_ID")
);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (1, 'State', '1789', 1, 9.96, 30266.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (2, 'Treasury', '1789', 2, 11.1, 115897.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (3, 'Defense', '1947', 3, 439.3, 3000000.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (4, 'Justice', '1870', 4, 23.4, 112557.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (5, 'Interior', '1849', 5, 10.7, 71436.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (6, 'Agriculture', '1889', 6, 77.6, 109832.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (7, 'Commerce', '1903', 7, 6.2, 36000.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (8, 'Labor', '1913', 8, 59.7, 17347.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (9, 'Health and Human Services', '1953', 9, 543.2, 67000.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (10, 'Housing and Urban Development', '1965', 10, 46.2, 10600.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (11, 'Transportation', '1966', 11, 58.0, 58622.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (12, 'Energy', '1977', 12, 21.5, 116100.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (13, 'Education', '1979', 13, 62.8, 4487.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (14, 'Veterans Affairs', '1989', 14, 73.2, 235000.0);
INSERT INTO "department" ("Department_ID", "Name", "Creation", "Ranking", "Budget_in_Billions", "Num_Employees") VALUES (15, 'Homeland Security', '2002', 15, 44.6, 208000.0);
CREATE TABLE "head" (
"head_ID" int,
"name" text,
"born_state" text,
"age" real,
PRIMARY KEY ("head_ID")
);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (1, 'Tiger Woods', 'Alabama', 67.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (2, 'Sergio García', 'California', 68.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (3, 'K. J. Choi', 'Alabama', 69.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (4, 'Dudley Hart', 'California', 52.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (5, 'Jeff Maggert', 'Delaware', 53.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (6, 'Billy Mayfair', 'California', 69.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (7, 'Stewart Cink', 'Florida', 50.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (8, 'Nick Faldo', 'California', 56.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (9, 'Pádraig Harrington', 'Connecticut', 43.0);
INSERT INTO "head" ("head_ID", "name", "born_state", "age") VALUES (10, 'Franklin Langham', 'Connecticut', 67.0);
CREATE TABLE "management" (
"department_ID" int,
"head_ID" int,
"temporary_acting" text,
PRIMARY KEY ("Department_ID","head_ID"),
FOREIGN KEY ("Department_ID") REFERENCES `department`("Department_ID"),
FOREIGN KEY ("head_ID") REFERENCES `head`("head_ID")
);
INSERT INTO "management" ("department_ID", "head_ID", "temporary_acting") VALUES (2, 5, 'Yes');
INSERT INTO "management" ("department_ID", "head_ID", "temporary_acting") VALUES (15, 4, 'Yes');
INSERT INTO "management" ("department_ID", "head_ID", "temporary_acting") VALUES (2, 6, 'Yes');
INSERT INTO "management" ("department_ID", "head_ID", "temporary_acting") VALUES (7, 3, 'No');
INSERT INTO "management" ("department_ID", "head_ID", "temporary_acting") VALUES (11, 10, 'No');
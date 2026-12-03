PRAGMA foreign_keys=OFF;
CREATE TABLE "Ship" (
"Ship_ID" int,
"Name" text,
"Type" text,
"Built_Year" real,
"Class" text,
"Flag" text,
PRIMARY KEY ("Ship_ID")
);
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (1, 'HMS Manxman', 'Panamax', 1997.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (2, 'HMS Gorgon', 'Panamax', 1998.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (3, 'HM Cutter Avenger', 'Panamax', 1997.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (4, 'HM Schooner Hotspur', 'Panamax', 1998.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (5, 'HMS Destiny', 'Panamax', 1998.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (6, 'HMS Trojan', 'Panamax', 1997.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (7, 'HM Sloop Sparrow', 'Panamax', 1997.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (8, 'HMS Phalarope', 'Panamax', 1997.0, 'KR', 'Panama');
INSERT INTO "Ship" ("Ship_ID", "Name", "Type", "Built_Year", "Class", "Flag") VALUES (9, 'HMS Undine', 'Panamax', 1998.0, 'GL', 'Malta');
CREATE TABLE "captain" (
"Captain_ID" int,
"Name" text,
"Ship_ID" int,
"age" text,
"Class" text,
"Rank" text,
PRIMARY KEY ("Captain_ID"),
FOREIGN KEY ("Ship_ID") REFERENCES "Ship"("Ship_ID")
);
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (1, 'Captain Sir Henry Langford', 1, '40', 'Third-rate ship of the line', 'Midshipman');
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (2, 'Captain Beves Conway', 2, '54', 'Third-rate ship of the line', 'Midshipman');
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (3, 'Lieutenant Hugh Bolitho', 3, '43', 'Cutter', 'Midshipman');
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (4, 'Lieutenant Montagu Verling', 4, '45', 'Armed schooner', 'Midshipman');
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (5, 'Captain Henry Dumaresq', 5, '38', 'Frigate', 'Lieutenant');
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (6, 'Captain Gilbert Pears', 2, '60', 'Third-rate ship of the line', 'Lieutenant');
INSERT INTO "captain" ("Captain_ID", "Name", "Ship_ID", "age", "Class", "Rank") VALUES (7, 'Commander Richard Bolitho', 3, '38', 'Sloop-of-war', 'Commander, junior captain');
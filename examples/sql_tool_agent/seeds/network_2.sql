PRAGMA foreign_keys=OFF;
CREATE TABLE Person (
  name varchar(20) PRIMARY KEY,
  age INTEGER,
  city TEXT,
  gender TEXT,
  job TEXT
);
INSERT INTO "Person" ("name", "age", "city", "gender", "job") VALUES ('Alice', 25, 'new york city', 'female', 'student');
INSERT INTO "Person" ("name", "age", "city", "gender", "job") VALUES ('Bob', 35, 'salt lake city', 'male', 'engineer');
INSERT INTO "Person" ("name", "age", "city", "gender", "job") VALUES ('Zach', 45, 'austin', 'male', 'doctor');
INSERT INTO "Person" ("name", "age", "city", "gender", "job") VALUES ('Dan', 26, 'chicago', 'female', 'student');
CREATE TABLE PersonFriend (
  name varchar(20),
  friend varchar(20),
  year INTEGER,
  FOREIGN KEY (name) REFERENCES Person(name),
  FOREIGN KEY (friend) REFERENCES Person(name)
);
INSERT INTO "PersonFriend" ("name", "friend", "year") VALUES ('Alice', 'Bob', 10);
INSERT INTO "PersonFriend" ("name", "friend", "year") VALUES ('Zach', 'Dan', 12);
INSERT INTO "PersonFriend" ("name", "friend", "year") VALUES ('Bob', 'Zach', 5);
INSERT INTO "PersonFriend" ("name", "friend", "year") VALUES ('Zach', 'Alice', 6);
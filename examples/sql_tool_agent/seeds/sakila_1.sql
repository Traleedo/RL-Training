PRAGMA foreign_keys=OFF;
CREATE TABLE actor (
  actor_id SMALLINT UNSIGNED NOT NULL,
  first_name VARCHAR(45) NOT NULL,
  last_name VARCHAR(45) NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (actor_id)
);
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (1, 'PENELOPE', 'GUINESS', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (2, 'NICK', 'WAHLBERG', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (3, 'ED', 'CHASE', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (4, 'JENNIFER', 'DAVIS', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (5, 'JOHNNY', 'LOLLOBRIGIDA', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (6, 'BETTE', 'NICHOLSON', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (7, 'GRACE', 'MOSTEL', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (8, 'MATTHEW', 'JOHANSSON', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (9, 'JOE', 'SWANK', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (10, 'CHRISTIAN', 'GABLE', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (11, 'ZERO', 'CAGE', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (12, 'KARL', 'BERRY', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (13, 'UMA', 'WOOD', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (14, 'VIVIEN', 'BERGEN', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (15, 'CUBA', 'OLIVIER', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (16, 'FRED', 'COSTNER', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (17, 'HELEN', 'VOIGHT', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (18, 'DAN', 'TORN', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (19, 'BOB', 'FAWCETT', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (20, 'LUCILLE', 'TRACY', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (21, 'KIRSTEN', 'PALTROW', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (22, 'ELVIS', 'MARX', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (23, 'SANDRA', 'KILMER', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (24, 'CAMERON', 'STREEP', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (25, 'KEVIN', 'BLOOM', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (26, 'RIP', 'CRAWFORD', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (27, 'JULIA', 'MCQUEEN', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (28, 'WOODY', 'HOFFMAN', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (29, 'ALEC', 'WAYNE', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (30, 'SANDRA', 'PECK', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (31, 'SISSY', 'SOBIESKI', '2006-02-15 04:34:33');
INSERT INTO "actor" ("actor_id", "first_name", "last_name", "last_update") VALUES (32, 'TIM', 'HACKMAN', '2006-02-15 04:34:33');
CREATE TABLE address (
  address_id SMALLINT UNSIGNED NOT NULL,
  address VARCHAR(50) NOT NULL,
  address2 VARCHAR(50) DEFAULT NULL,
  district VARCHAR(20) NOT NULL,
  city_id SMALLINT UNSIGNED NOT NULL,
  postal_code VARCHAR(10) DEFAULT NULL,
  phone VARCHAR(20) NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (address_id),
  FOREIGN KEY (city_id) REFERENCES city (city_id)
);
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (1, '47 MySakila Drive', NULL, 'Alberta', 300, '', '', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (2, '28 MySQL Boulevard', NULL, 'QLD', 576, '', '', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (3, '23 Workhaven Lane', NULL, 'Alberta', 300, '', '14033335568', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (4, '1411 Lillydale Drive', NULL, 'QLD', 576, '', '6172235589', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (5, '1913 Hanoi Way', '', 'Nagasaki', 463, '35200', '28303384290', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (6, '1121 Loja Avenue', '', 'California', 449, '17886', '838635286649', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (7, '692 Joliet Street', '', 'Attika', 38, '83579', '448477190408', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (8, '1566 Inegl Manor', '', 'Mandalay', 349, '53561', '705814003527', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (9, '53 Idfu Parkway', '', 'Nantou', 361, '42399', '10655648674', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (10, '1795 Santiago de Compostela Way', '', 'Texas', 295, '18743', '860452626434', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (11, '900 Santiago de Compostela Parkway', '', 'Central Serbia', 280, '93896', '716571220373', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (12, '478 Joliet Way', '', 'Hamilton', 200, '77948', '657282285970', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (13, '613 Korolev Drive', '', 'Masqat', 329, '45844', '380657522649', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (14, '1531 Sal Drive', '', 'Esfahan', 162, '53628', '648856936185', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (15, '1542 Tarlac Parkway', '', 'Kanagawa', 440, '1027', '635297277345', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (16, '808 Bhopal Manor', '', 'Haryana', 582, '10672', '465887807014', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (17, '270 Amroha Parkway', '', 'Osmaniye', 384, '29610', '695479687538', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (18, '770 Bydgoszcz Avenue', '', 'California', 120, '16266', '517338314235', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (19, '419 Iligan Lane', '', 'Madhya Pradesh', 76, '72878', '990911107354', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (20, '360 Toulouse Parkway', '', 'England', 495, '54308', '949312333307', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (21, '270 Toulon Boulevard', '', 'Kalmykia', 156, '81766', '407752414682', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (22, '320 Brest Avenue', '', 'Kaduna', 252, '43331', '747791594069', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (23, '1417 Lancaster Avenue', '', 'Northern Cape', 267, '72192', '272572357893', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (24, '1688 Okara Way', '', 'Nothwest Border Prov', 327, '21954', '144453869132', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (25, '262 A Corua (La Corua) Parkway', '', 'Dhaka', 525, '34418', '892775750063', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (26, '28 Charlotte Amalie Street', '', 'Rabat-Sal-Zammour-Z', 443, '37551', '161968374323', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (27, '1780 Hino Boulevard', '', 'Liepaja', 303, '7716', '902731229323', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (28, '96 Tafuna Way', '', 'Crdoba', 128, '99865', '934730187245', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (29, '934 San Felipe de Puerto Plata Street', '', 'Sind', 472, '99780', '196495945706', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (30, '18 Duisburg Boulevard', '', '', 121, '58327', '998009777982', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (31, '217 Botshabelo Place', '', 'Southern Mindanao', 138, '49521', '665356572025', '2006-02-15 04:45:30');
INSERT INTO "address" ("address_id", "address", "address2", "district", "city_id", "postal_code", "phone", "last_update") VALUES (32, '1425 Shikarpur Manor', '', 'Bihar', 346, '65599', '678220867005', '2006-02-15 04:45:30');
CREATE TABLE category (
  category_id TINYINT UNSIGNED NOT NULL,
  name VARCHAR(25) NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (category_id)
);
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (1, 'Action', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (2, 'Animation', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (3, 'Children', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (4, 'Classics', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (5, 'Comedy', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (6, 'Documentary', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (7, 'Drama', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (8, 'Family', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (9, 'Foreign', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (10, 'Games', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (11, 'Horror', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (12, 'Music', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (13, 'New', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (14, 'Sci-Fi', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (15, 'Sports', '2006-02-15 04:46:27');
INSERT INTO "category" ("category_id", "name", "last_update") VALUES (16, 'Travel', '2006-02-15 04:46:27');
CREATE TABLE city (
  city_id SMALLINT UNSIGNED NOT NULL,
  city VARCHAR(50) NOT NULL,
  country_id SMALLINT UNSIGNED NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (city_id),
  FOREIGN KEY (country_id) REFERENCES country (country_id)
);
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (1, 'A Corua (La Corua)', 87, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (2, 'Abha', 82, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (3, 'Abu Dhabi', 101, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (4, 'Acua', 60, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (5, 'Adana', 97, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (6, 'Addis Abeba', 31, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (7, 'Aden', 107, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (8, 'Adoni', 44, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (9, 'Ahmadnagar', 44, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (10, 'Akishima', 50, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (11, 'Akron', 103, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (12, 'al-Ayn', 101, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (13, 'al-Hawiya', 82, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (14, 'al-Manama', 11, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (15, 'al-Qadarif', 89, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (16, 'al-Qatif', 82, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (17, 'Alessandria', 49, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (18, 'Allappuzha (Alleppey)', 44, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (19, 'Allende', 60, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (20, 'Almirante Brown', 6, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (21, 'Alvorada', 15, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (22, 'Ambattur', 44, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (23, 'Amersfoort', 67, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (24, 'Amroha', 44, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (25, 'Angra dos Reis', 15, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (26, 'Anpolis', 15, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (27, 'Antofagasta', 22, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (28, 'Aparecida de Goinia', 15, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (29, 'Apeldoorn', 67, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (30, 'Araatuba', 15, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (31, 'Arak', 46, '2006-02-15 04:45:25');
INSERT INTO "city" ("city_id", "city", "country_id", "last_update") VALUES (32, 'Arecibo', 77, '2006-02-15 04:45:25');
CREATE TABLE country (
  country_id SMALLINT UNSIGNED NOT NULL,
  country VARCHAR(50) NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (country_id)
);
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (1, 'Afghanistan', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (2, 'Algeria', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (3, 'American Samoa', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (4, 'Angola', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (5, 'Anguilla', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (6, 'Argentina', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (7, 'Armenia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (8, 'Australia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (9, 'Austria', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (10, 'Azerbaijan', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (11, 'Bahrain', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (12, 'Bangladesh', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (13, 'Belarus', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (14, 'Bolivia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (15, 'Brazil', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (16, 'Brunei', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (17, 'Bulgaria', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (18, 'Cambodia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (19, 'Cameroon', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (20, 'Canada', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (21, 'Chad', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (22, 'Chile', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (23, 'China', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (24, 'Colombia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (25, 'Congo, The Democratic Republic of the', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (26, 'Czech Republic', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (27, 'Dominican Republic', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (28, 'Ecuador', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (29, 'Egypt', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (30, 'Estonia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (31, 'Ethiopia', '2006-02-15 04:44:00');
INSERT INTO "country" ("country_id", "country", "last_update") VALUES (32, 'Faroe Islands', '2006-02-15 04:44:00');
CREATE TABLE customer (
  customer_id SMALLINT UNSIGNED NOT NULL,
  store_id TINYINT UNSIGNED NOT NULL,
  first_name VARCHAR(45) NOT NULL,
  last_name VARCHAR(45) NOT NULL,
  email VARCHAR(50) DEFAULT NULL,
  address_id SMALLINT UNSIGNED NOT NULL,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  create_date DATETIME NOT NULL,
  last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (customer_id),
  FOREIGN KEY (address_id) REFERENCES address (address_id),
  FOREIGN KEY (store_id) REFERENCES store (store_id)
);
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (1, 1, 'MARY', 'SMITH', 'MARY.SMITH@sakilacustomer.org', 5, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (2, 1, 'PATRICIA', 'JOHNSON', 'PATRICIA.JOHNSON@sakilacustomer.org', 6, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (3, 1, 'LINDA', 'WILLIAMS', 'LINDA.WILLIAMS@sakilacustomer.org', 7, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (4, 2, 'BARBARA', 'JONES', 'BARBARA.JONES@sakilacustomer.org', 8, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (5, 1, 'ELIZABETH', 'BROWN', 'ELIZABETH.BROWN@sakilacustomer.org', 9, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (6, 2, 'JENNIFER', 'DAVIS', 'JENNIFER.DAVIS@sakilacustomer.org', 10, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (7, 1, 'MARIA', 'MILLER', 'MARIA.MILLER@sakilacustomer.org', 11, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (8, 2, 'SUSAN', 'WILSON', 'SUSAN.WILSON@sakilacustomer.org', 12, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (9, 2, 'MARGARET', 'MOORE', 'MARGARET.MOORE@sakilacustomer.org', 13, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (10, 1, 'DOROTHY', 'TAYLOR', 'DOROTHY.TAYLOR@sakilacustomer.org', 14, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (11, 2, 'LISA', 'ANDERSON', 'LISA.ANDERSON@sakilacustomer.org', 15, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (12, 1, 'NANCY', 'THOMAS', 'NANCY.THOMAS@sakilacustomer.org', 16, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (13, 2, 'KAREN', 'JACKSON', 'KAREN.JACKSON@sakilacustomer.org', 17, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (14, 2, 'BETTY', 'WHITE', 'BETTY.WHITE@sakilacustomer.org', 18, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (15, 1, 'HELEN', 'HARRIS', 'HELEN.HARRIS@sakilacustomer.org', 19, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (16, 2, 'SANDRA', 'MARTIN', 'SANDRA.MARTIN@sakilacustomer.org', 20, 0, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (17, 1, 'DONNA', 'THOMPSON', 'DONNA.THOMPSON@sakilacustomer.org', 21, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (18, 2, 'CAROL', 'GARCIA', 'CAROL.GARCIA@sakilacustomer.org', 22, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (19, 1, 'RUTH', 'MARTINEZ', 'RUTH.MARTINEZ@sakilacustomer.org', 23, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (20, 2, 'SHARON', 'ROBINSON', 'SHARON.ROBINSON@sakilacustomer.org', 24, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (21, 1, 'MICHELLE', 'CLARK', 'MICHELLE.CLARK@sakilacustomer.org', 25, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (22, 1, 'LAURA', 'RODRIGUEZ', 'LAURA.RODRIGUEZ@sakilacustomer.org', 26, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (23, 2, 'SARAH', 'LEWIS', 'SARAH.LEWIS@sakilacustomer.org', 27, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (24, 2, 'KIMBERLY', 'LEE', 'KIMBERLY.LEE@sakilacustomer.org', 28, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (25, 1, 'DEBORAH', 'WALKER', 'DEBORAH.WALKER@sakilacustomer.org', 29, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (26, 2, 'JESSICA', 'HALL', 'JESSICA.HALL@sakilacustomer.org', 30, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (27, 2, 'SHIRLEY', 'ALLEN', 'SHIRLEY.ALLEN@sakilacustomer.org', 31, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (28, 1, 'CYNTHIA', 'YOUNG', 'CYNTHIA.YOUNG@sakilacustomer.org', 32, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (29, 2, 'ANGELA', 'HERNANDEZ', 'ANGELA.HERNANDEZ@sakilacustomer.org', 33, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (30, 1, 'MELISSA', 'KING', 'MELISSA.KING@sakilacustomer.org', 34, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (31, 2, 'BRENDA', 'WRIGHT', 'BRENDA.WRIGHT@sakilacustomer.org', 35, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
INSERT INTO "customer" ("customer_id", "store_id", "first_name", "last_name", "email", "address_id", "active", "create_date", "last_update") VALUES (32, 1, 'AMY', 'LOPEZ', 'AMY.LOPEZ@sakilacustomer.org', 36, 1, '2006-02-14 22:04:36', '2006-02-15 04:57:20');
CREATE TABLE film (
  film_id SMALLINT UNSIGNED NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT DEFAULT NULL,
  release_year YEAR DEFAULT NULL,
  language_id TINYINT UNSIGNED NOT NULL,
  original_language_id TINYINT UNSIGNED DEFAULT NULL,
  rental_duration TINYINT UNSIGNED NOT NULL DEFAULT 3,
  rental_rate DECIMAL(4,2) NOT NULL DEFAULT 4.99,
  length SMALLINT UNSIGNED DEFAULT NULL,
  replacement_cost DECIMAL(5,2) NOT NULL DEFAULT 19.99,
  rating DEFAULT 'G',
  special_features DEFAULT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (film_id),
  FOREIGN KEY (language_id) REFERENCES language (language_id),
  FOREIGN KEY (original_language_id) REFERENCES language (language_id)
);
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (1, 'ACADEMY DINOSAUR', 'A Epic Drama of a Feminist And a Mad Scientist who must Battle a Teacher in The Canadian Rockies', 2006, 1, NULL, 6, 0.99, 86, 20.99, 'PG', 'Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (2, 'ACE GOLDFINGER', 'A Astounding Epistle of a Database Administrator And a Explorer who must Find a Car in Ancient China', 2006, 1, NULL, 3, 4.99, 48, 12.99, 'G', 'Trailers,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (3, 'ADAPTATION HOLES', 'A Astounding Reflection of a Lumberjack And a Car who must Sink a Lumberjack in A Baloon Factory', 2006, 1, NULL, 7, 2.99, 50, 18.99, 'NC-17', 'Trailers,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (4, 'AFFAIR PREJUDICE', 'A Fanciful Documentary of a Frisbee And a Lumberjack who must Chase a Monkey in A Shark Tank', 2006, 1, NULL, 5, 2.99, 117, 26.99, 'G', 'Commentaries,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (5, 'AFRICAN EGG', 'A Fast-Paced Documentary of a Pastry Chef And a Dentist who must Pursue a Forensic Psychologist in The Gulf of Mexico', 2006, 1, NULL, 6, 2.99, 130, 22.99, 'G', 'Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (6, 'AGENT TRUMAN', 'A Intrepid Panorama of a Robot And a Boy who must Escape a Sumo Wrestler in Ancient China', 2006, 1, NULL, 3, 2.99, 169, 17.99, 'PG', 'Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (7, 'AIRPLANE SIERRA', 'A Touching Saga of a Hunter And a Butler who must Discover a Butler in A Jet Boat', 2006, 1, NULL, 6, 4.99, 62, 28.99, 'PG-13', 'Trailers,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (8, 'AIRPORT POLLOCK', 'A Epic Tale of a Moose And a Girl who must Confront a Monkey in Ancient India', 2006, 1, NULL, 6, 4.99, 54, 15.99, 'R', 'Trailers', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (9, 'ALABAMA DEVIL', 'A Thoughtful Panorama of a Database Administrator And a Mad Scientist who must Outgun a Mad Scientist in A Jet Boat', 2006, 1, NULL, 3, 2.99, 114, 21.99, 'PG-13', 'Trailers,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (10, 'ALADDIN CALENDAR', 'A Action-Packed Tale of a Man And a Lumberjack who must Reach a Feminist in Ancient China', 2006, 1, NULL, 6, 4.99, 63, 24.99, 'NC-17', 'Trailers,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (11, 'ALAMO VIDEOTAPE', 'A Boring Epistle of a Butler And a Cat who must Fight a Pastry Chef in A MySQL Convention', 2006, 1, NULL, 6, 0.99, 126, 16.99, 'G', 'Commentaries,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (12, 'ALASKA PHANTOM', 'A Fanciful Saga of a Hunter And a Pastry Chef who must Vanquish a Boy in Australia', 2006, 1, NULL, 6, 0.99, 136, 22.99, 'PG', 'Commentaries,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (13, 'ALI FOREVER', 'A Action-Packed Drama of a Dentist And a Crocodile who must Battle a Feminist in The Canadian Rockies', 2006, 1, NULL, 4, 4.99, 150, 21.99, 'PG', 'Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (14, 'ALICE FANTASIA', 'A Emotional Drama of a A Shark And a Database Administrator who must Vanquish a Pioneer in Soviet Georgia', 2006, 1, NULL, 6, 0.99, 94, 23.99, 'NC-17', 'Trailers,Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (15, 'ALIEN CENTER', 'A Brilliant Drama of a Cat And a Mad Scientist who must Battle a Feminist in A MySQL Convention', 2006, 1, NULL, 5, 2.99, 46, 10.99, 'NC-17', 'Trailers,Commentaries,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (16, 'ALLEY EVOLUTION', 'A Fast-Paced Drama of a Robot And a Composer who must Battle a Astronaut in New Orleans', 2006, 1, NULL, 6, 2.99, 180, 23.99, 'NC-17', 'Trailers,Commentaries', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (17, 'ALONE TRIP', 'A Fast-Paced Character Study of a Composer And a Dog who must Outgun a Boat in An Abandoned Fun House', 2006, 1, NULL, 3, 0.99, 82, 14.99, 'R', 'Trailers,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (18, 'ALTER VICTORY', 'A Thoughtful Drama of a Composer And a Feminist who must Meet a Secret Agent in The Canadian Rockies', 2006, 1, NULL, 6, 0.99, 57, 27.99, 'PG-13', 'Trailers,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (19, 'AMADEUS HOLY', 'A Emotional Display of a Pioneer And a Technical Writer who must Battle a Man in A Baloon', 2006, 1, NULL, 6, 0.99, 113, 20.99, 'PG', 'Commentaries,Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (20, 'AMELIE HELLFIGHTERS', 'A Boring Drama of a Woman And a Squirrel who must Conquer a Student in A Baloon', 2006, 1, NULL, 4, 4.99, 79, 23.99, 'R', 'Commentaries,Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (21, 'AMERICAN CIRCUS', 'A Insightful Drama of a Girl And a Astronaut who must Face a Database Administrator in A Shark Tank', 2006, 1, NULL, 3, 4.99, 129, 17.99, 'R', 'Commentaries,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (22, 'AMISTAD MIDSUMMER', 'A Emotional Character Study of a Dentist And a Crocodile who must Meet a Sumo Wrestler in California', 2006, 1, NULL, 6, 2.99, 85, 10.99, 'G', 'Commentaries,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (23, 'ANACONDA CONFESSIONS', 'A Lacklusture Display of a Dentist And a Dentist who must Fight a Girl in Australia', 2006, 1, NULL, 3, 0.99, 92, 9.99, 'R', 'Trailers,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (24, 'ANALYZE HOOSIERS', 'A Thoughtful Display of a Explorer And a Pastry Chef who must Overcome a Feminist in The Sahara Desert', 2006, 1, NULL, 6, 2.99, 181, 19.99, 'R', 'Trailers,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (25, 'ANGELS LIFE', 'A Thoughtful Display of a Woman And a Astronaut who must Battle a Robot in Berlin', 2006, 1, NULL, 3, 2.99, 74, 15.99, 'G', 'Trailers', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (26, 'ANNIE IDENTITY', 'A Amazing Panorama of a Pastry Chef And a Boat who must Escape a Woman in An Abandoned Amusement Park', 2006, 1, NULL, 3, 0.99, 86, 15.99, 'G', 'Commentaries,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (27, 'ANONYMOUS HUMAN', 'A Amazing Reflection of a Database Administrator And a Astronaut who must Outrace a Database Administrator in A Shark Tank', 2006, 1, NULL, 7, 0.99, 179, 12.99, 'NC-17', 'Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (28, 'ANTHEM LUKE', 'A Touching Panorama of a Waitress And a Woman who must Outrace a Dog in An Abandoned Amusement Park', 2006, 1, NULL, 5, 4.99, 91, 16.99, 'PG-13', 'Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (29, 'ANTITRUST TOMATOES', 'A Fateful Yarn of a Womanizer And a Feminist who must Succumb a Database Administrator in Ancient India', 2006, 1, NULL, 5, 2.99, 168, 11.99, 'NC-17', 'Trailers,Commentaries,Deleted Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (30, 'ANYTHING SAVANNAH', 'A Epic Story of a Pastry Chef And a Woman who must Chase a Feminist in An Abandoned Fun House', 2006, 1, NULL, 4, 2.99, 82, 27.99, 'R', 'Trailers,Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (31, 'APACHE DIVINE', 'A Awe-Inspiring Reflection of a Pastry Chef And a Teacher who must Overcome a Sumo Wrestler in A U-Boat', 2006, 1, NULL, 5, 4.99, 92, 16.99, 'NC-17', 'Commentaries,Deleted Scenes,Behind the Scenes', '2006-02-15 05:03:42');
INSERT INTO "film" ("film_id", "title", "description", "release_year", "language_id", "original_language_id", "rental_duration", "rental_rate", "length", "replacement_cost", "rating", "special_features", "last_update") VALUES (32, 'APOCALYPSE FLAMINGOS', 'A Astounding Story of a Dog And a Squirrel who must Defeat a Woman in An Abandoned Amusement Park', 2006, 1, NULL, 6, 4.99, 119, 11.99, 'R', 'Trailers,Commentaries', '2006-02-15 05:03:42');
CREATE TABLE film_actor (
  actor_id SMALLINT UNSIGNED NOT NULL,
  film_id SMALLINT UNSIGNED NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (actor_id,film_id),
 FOREIGN KEY (actor_id) REFERENCES actor (actor_id),
  FOREIGN KEY (film_id) REFERENCES film (film_id)
);
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 1, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 23, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 25, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 106, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 140, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 166, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 277, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 361, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 438, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 499, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 506, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 509, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 605, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 635, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 749, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 832, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 939, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 970, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (1, 980, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 3, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 31, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 47, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 105, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 132, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 145, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 226, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 249, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 314, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 321, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 357, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 369, '2006-02-15 05:05:03');
INSERT INTO "film_actor" ("actor_id", "film_id", "last_update") VALUES (2, 399, '2006-02-15 05:05:03');
CREATE TABLE film_category (
  film_id SMALLINT UNSIGNED NOT NULL,
  category_id TINYINT UNSIGNED NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (film_id, category_id),
  FOREIGN KEY (film_id) REFERENCES film (film_id),
  FOREIGN KEY (category_id) REFERENCES category (category_id)
);
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (1, 6, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (2, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (3, 6, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (4, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (5, 8, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (6, 9, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (7, 5, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (8, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (9, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (10, 15, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (11, 9, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (12, 12, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (13, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (14, 4, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (15, 9, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (16, 9, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (17, 12, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (18, 2, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (19, 1, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (20, 12, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (21, 1, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (22, 13, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (23, 2, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (24, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (25, 13, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (26, 14, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (27, 15, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (28, 5, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (29, 1, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (30, 11, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (31, 8, '2006-02-15 05:07:09');
INSERT INTO "film_category" ("film_id", "category_id", "last_update") VALUES (32, 13, '2006-02-15 05:07:09');
CREATE TABLE film_text (
  film_id SMALLINT NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  PRIMARY KEY  (film_id)
);
CREATE TABLE inventory (
  inventory_id MEDIUMINT UNSIGNED NOT NULL,
  film_id SMALLINT UNSIGNED NOT NULL,
  store_id TINYINT UNSIGNED NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (inventory_id),
  FOREIGN KEY (store_id) REFERENCES store (store_id),
  FOREIGN KEY (film_id) REFERENCES film (film_id)
);
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (1, 1, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (2, 1, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (3, 1, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (4, 1, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (5, 1, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (6, 1, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (7, 1, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (8, 1, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (9, 2, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (10, 2, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (11, 2, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (12, 3, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (13, 3, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (14, 3, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (15, 3, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (16, 4, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (17, 4, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (18, 4, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (19, 4, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (20, 4, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (21, 4, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (22, 4, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (23, 5, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (24, 5, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (25, 5, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (26, 6, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (27, 6, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (28, 6, 1, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (29, 6, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (30, 6, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (31, 6, 2, '2006-02-15 05:09:17');
INSERT INTO "inventory" ("inventory_id", "film_id", "store_id", "last_update") VALUES (32, 7, 1, '2006-02-15 05:09:17');
CREATE TABLE language (
  language_id TINYINT UNSIGNED NOT NULL,
  name CHAR(20) NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (language_id)
);
CREATE TABLE payment (
  payment_id SMALLINT UNSIGNED NOT NULL,
  customer_id SMALLINT UNSIGNED NOT NULL,
  staff_id TINYINT UNSIGNED NOT NULL,
  rental_id INT DEFAULT NULL,
  amount DECIMAL(5,2) NOT NULL,
  payment_date DATETIME NOT NULL,
  last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (payment_id),
  FOREIGN KEY (rental_id) REFERENCES rental (rental_id),
  FOREIGN KEY (customer_id) REFERENCES customer (customer_id),
  FOREIGN KEY (staff_id) REFERENCES staff (staff_id)
);
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (1, 1, 1, 76, 2.99, '2005-05-25 11:30:37', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (2, 1, 1, 573, 0.99, '2005-05-28 10:35:23', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (3, 1, 1, 1185, 5.99, '2005-06-15 00:54:12', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (4, 1, 2, 1422, 0.99, '2005-06-15 18:02:53', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (5, 1, 2, 1476, 9.99, '2005-06-15 21:08:46', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (6, 1, 1, 1725, 4.99, '2005-06-16 15:18:57', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (7, 1, 1, 2308, 4.99, '2005-06-18 08:41:48', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (8, 1, 2, 2363, 0.99, '2005-06-18 13:33:59', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (9, 1, 1, 3284, 3.99, '2005-06-21 06:24:45', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (10, 1, 2, 4526, 5.99, '2005-07-08 03:17:05', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (11, 1, 1, 4611, 5.99, '2005-07-08 07:33:56', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (12, 1, 1, 5244, 4.99, '2005-07-09 13:24:07', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (13, 1, 1, 5326, 4.99, '2005-07-09 16:38:01', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (14, 1, 1, 6163, 7.99, '2005-07-11 10:13:46', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (15, 1, 2, 7273, 2.99, '2005-07-27 11:31:22', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (16, 1, 1, 7841, 4.99, '2005-07-28 09:04:45', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (17, 1, 2, 8033, 4.99, '2005-07-28 16:18:23', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (18, 1, 1, 8074, 0.99, '2005-07-28 17:33:39', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (19, 1, 2, 8116, 0.99, '2005-07-28 19:20:07', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (20, 1, 2, 8326, 2.99, '2005-07-29 03:58:49', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (21, 1, 2, 9571, 2.99, '2005-07-31 02:42:18', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (22, 1, 2, 10437, 4.99, '2005-08-01 08:51:04', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (23, 1, 2, 11299, 3.99, '2005-08-02 15:36:52', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (24, 1, 1, 11367, 0.99, '2005-08-02 18:01:38', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (25, 1, 2, 11824, 4.99, '2005-08-17 12:37:54', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (26, 1, 1, 12250, 0.99, '2005-08-18 03:57:29', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (27, 1, 2, 13068, 0.99, '2005-08-19 09:55:16', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (28, 1, 2, 13176, 2.99, '2005-08-19 13:56:54', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (29, 1, 1, 14762, 0.99, '2005-08-21 23:33:57', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (30, 1, 1, 14825, 1.99, '2005-08-22 01:27:57', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (31, 1, 2, 15298, 2.99, '2005-08-22 19:41:37', '2006-02-15 22:12:30');
INSERT INTO "payment" ("payment_id", "customer_id", "staff_id", "rental_id", "amount", "payment_date", "last_update") VALUES (32, 1, 1, 15315, 5.99, '2005-08-22 20:03:46', '2006-02-15 22:12:30');
CREATE TABLE rental (
  rental_id INT NOT NULL,
  rental_date DATETIME NOT NULL,
  inventory_id MEDIUMINT UNSIGNED NOT NULL,
  customer_id SMALLINT UNSIGNED NOT NULL,
  return_date DATETIME DEFAULT NULL,
  staff_id TINYINT UNSIGNED NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (rental_id),
  FOREIGN KEY (staff_id) REFERENCES staff (staff_id),
  FOREIGN KEY (inventory_id) REFERENCES inventory (inventory_id),
  FOREIGN KEY (customer_id) REFERENCES customer (customer_id)
);
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (1, '2005-05-24 22:53:30', 367, 130, '2005-05-26 22:04:30', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (2, '2005-05-24 22:54:33', 1525, 459, '2005-05-28 19:40:33', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (3, '2005-05-24 23:03:39', 1711, 408, '2005-06-01 22:12:39', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (4, '2005-05-24 23:04:41', 2452, 333, '2005-06-03 01:43:41', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (5, '2005-05-24 23:05:21', 2079, 222, '2005-06-02 04:33:21', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (6, '2005-05-24 23:08:07', 2792, 549, '2005-05-27 01:32:07', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (7, '2005-05-24 23:11:53', 3995, 269, '2005-05-29 20:34:53', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (8, '2005-05-24 23:31:46', 2346, 239, '2005-05-27 23:33:46', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (9, '2005-05-25 00:00:40', 2580, 126, '2005-05-28 00:22:40', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (10, '2005-05-25 00:02:21', 1824, 399, '2005-05-31 22:44:21', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (11, '2005-05-25 00:09:02', 4443, 142, '2005-06-02 20:56:02', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (12, '2005-05-25 00:19:27', 1584, 261, '2005-05-30 05:44:27', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (13, '2005-05-25 00:22:55', 2294, 334, '2005-05-30 04:28:55', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (14, '2005-05-25 00:31:15', 2701, 446, '2005-05-26 02:56:15', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (15, '2005-05-25 00:39:22', 3049, 319, '2005-06-03 03:30:22', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (16, '2005-05-25 00:43:11', 389, 316, '2005-05-26 04:42:11', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (17, '2005-05-25 01:06:36', 830, 575, '2005-05-27 00:43:36', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (18, '2005-05-25 01:10:47', 3376, 19, '2005-05-31 06:35:47', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (19, '2005-05-25 01:17:24', 1941, 456, '2005-05-31 06:00:24', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (20, '2005-05-25 01:48:41', 3517, 185, '2005-05-27 02:20:41', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (21, '2005-05-25 01:59:46', 146, 388, '2005-05-26 01:01:46', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (22, '2005-05-25 02:19:23', 727, 509, '2005-05-26 04:52:23', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (23, '2005-05-25 02:40:21', 4441, 438, '2005-05-29 06:34:21', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (24, '2005-05-25 02:53:02', 3273, 350, '2005-05-27 01:15:02', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (25, '2005-05-25 03:21:20', 3961, 37, '2005-05-27 21:25:20', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (26, '2005-05-25 03:36:50', 4371, 371, '2005-05-31 00:34:50', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (27, '2005-05-25 03:41:50', 1225, 301, '2005-05-30 01:13:50', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (28, '2005-05-25 03:42:37', 4068, 232, '2005-05-26 09:26:37', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (29, '2005-05-25 03:47:12', 611, 44, '2005-05-30 00:31:12', 2, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (30, '2005-05-25 04:01:32', 3744, 430, '2005-05-30 03:12:32', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (31, '2005-05-25 04:05:17', 4482, 369, '2005-05-30 07:15:17', 1, '2006-02-15 21:30:53');
INSERT INTO "rental" ("rental_id", "rental_date", "inventory_id", "customer_id", "return_date", "staff_id", "last_update") VALUES (32, '2005-05-25 04:06:21', 3832, 230, '2005-05-25 23:55:21', 1, '2006-02-15 21:30:53');
CREATE TABLE staff (
  staff_id TINYINT UNSIGNED NOT NULL,
  first_name VARCHAR(45) NOT NULL,
  last_name VARCHAR(45) NOT NULL,
  address_id SMALLINT UNSIGNED NOT NULL,
  picture BLOB DEFAULT NULL,
  email VARCHAR(50) DEFAULT NULL,
  store_id TINYINT UNSIGNED NOT NULL,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  username VARCHAR(16) NOT NULL,
  password VARCHAR(40) DEFAULT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (staff_id),
  --FOREIGN KEY (store_id) REFERENCES store (store_id),
  FOREIGN KEY (address_id) REFERENCES address (address_id)
);
CREATE TABLE store (
  store_id TINYINT UNSIGNED NOT NULL,
  manager_staff_id TINYINT UNSIGNED NOT NULL,
  address_id SMALLINT UNSIGNED NOT NULL,
  last_update TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (store_id),
  FOREIGN KEY (manager_staff_id) REFERENCES staff (staff_id),
  FOREIGN KEY (address_id) REFERENCES address (address_id)
);
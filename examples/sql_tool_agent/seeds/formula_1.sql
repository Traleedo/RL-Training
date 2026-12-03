PRAGMA foreign_keys=OFF;
CREATE TABLE "circuits" (
"circuitId" INTEGER PRIMARY KEY,
  "circuitRef" TEXT,
  "name" TEXT,
  "location" TEXT,
  "country" TEXT,
  "lat" REAL,
  "lng" REAL,
  "alt" TEXT,
  "url" TEXT
);
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (1, 'albert_park', 'Albert Park Grand Prix Circuit', 'Melbourne', 'Australia', -37.8497, 144.968, '10', 'http://en.wikipedia.org/wiki/Melbourne_Grand_Prix_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (2, 'sepang', 'Sepang International Circuit', 'Kuala Lumpur', 'Malaysia', 2.76083, 101.738, '', 'http://en.wikipedia.org/wiki/Sepang_International_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (3, 'bahrain', 'Bahrain International Circuit', 'Sakhir', 'Bahrain', 26.0325, 50.5106, '', 'http://en.wikipedia.org/wiki/Bahrain_International_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (4, 'catalunya', 'Circuit de Barcelona-Catalunya', 'Montmel_', 'Spain', 41.57, 2.26111, '', 'http://en.wikipedia.org/wiki/Circuit_de_Barcelona-Catalunya');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (5, 'istanbul', 'Istanbul Park', 'Istanbul', 'Turkey', 40.9517, 29.405, '', 'http://en.wikipedia.org/wiki/Istanbul_Park');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (6, 'monaco', 'Circuit de Monaco', 'Monte-Carlo', 'Monaco', 43.7347, 7.42056, '', 'http://en.wikipedia.org/wiki/Circuit_de_Monaco');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (7, 'villeneuve', 'Circuit Gilles Villeneuve', 'Montreal', 'Canada', 45.5, -73.5228, '', 'http://en.wikipedia.org/wiki/Circuit_Gilles_Villeneuve');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (8, 'magny_cours', 'Circuit de Nevers Magny-Cours', 'Magny Cours', 'France', 46.8642, 3.16361, '', 'http://en.wikipedia.org/wiki/Circuit_de_Nevers_Magny-Cours');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (9, 'silverstone', 'Silverstone Circuit', 'Silverstone', 'UK', 52.0786, -1.01694, '', 'http://en.wikipedia.org/wiki/Silverstone_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (10, 'hockenheimring', 'Hockenheimring', 'Hockenheim', 'Germany', 49.3278, 8.56583, '', 'http://en.wikipedia.org/wiki/Hockenheimring');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (11, 'hungaroring', 'Hungaroring', 'Budapest', 'Hungary', 47.5789, 19.2486, '', 'http://en.wikipedia.org/wiki/Hungaroring');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (12, 'valencia', 'Valencia Street Circuit', 'Valencia', 'Spain', 39.4589, -0.331667, '', 'http://en.wikipedia.org/wiki/Valencia_Street_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (13, 'spa', 'Circuit de Spa-Francorchamps', 'Spa', 'Belgium', 50.4372, 5.97139, '', 'http://en.wikipedia.org/wiki/Circuit_de_Spa-Francorchamps');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (14, 'monza', 'Autodromo Nazionale di Monza', 'Monza', 'Italy', 45.6156, 9.28111, '', 'http://en.wikipedia.org/wiki/Autodromo_Nazionale_Monza');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (15, 'marina_bay', 'Marina Bay Street Circuit', 'Marina Bay', 'Singapore', 1.2914, 103.864, '', 'http://en.wikipedia.org/wiki/Marina_Bay_Street_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (16, 'fuji', 'Fuji Speedway', 'Oyama', 'Japan', 35.3717, 138.927, '', 'http://en.wikipedia.org/wiki/Fuji_Speedway');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (17, 'shanghai', 'Shanghai International Circuit', 'Shanghai', 'China', 31.3389, 121.22, '', 'http://en.wikipedia.org/wiki/Shanghai_International_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (18, 'interlagos', 'Aut_dromo Jo Carlos Pace', 'Ṣo Paulo', 'Brazil', -23.7036, -46.6997, '', 'http://en.wikipedia.org/wiki/Aut%C3%B3dromo_Jos%C3%A9_Carlos_Pace');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (19, 'indianapolis', 'Indianapolis Motor Speedway', 'Indianapolis', 'USA', 39.795, -86.2347, '', 'http://en.wikipedia.org/wiki/Indianapolis_Motor_Speedway');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (20, 'nurburgring', 'N_rburgring', 'N_rburg', 'Germany', 50.3356, 6.9475, '', 'http://en.wikipedia.org/wiki/N%C3%BCrburgring');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (21, 'imola', 'Autodromo Enzo e Dino Ferrari', 'Imola', 'Italy', 44.3439, 11.7167, '', 'http://en.wikipedia.org/wiki/Autodromo_Enzo_e_Dino_Ferrari');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (22, 'suzuka', 'Suzuka Circuit', 'Suzuka', 'Japan', 34.8431, 136.541, '', 'http://en.wikipedia.org/wiki/Suzuka_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (23, 'osterreichring', 'A1-Ring', 'Spielburg', 'Austria', 47.2197, 14.7647, '', 'http://en.wikipedia.org/wiki/A1-Ring');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (24, 'yas_marina', 'Yas Marina Circuit', 'Abu Dhabi', 'UAE', 24.4672, 54.6031, '', 'http://en.wikipedia.org/wiki/Yas_Marina_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (25, 'galvez', 'Aut_dromo Juan y Oscar Glvez', 'Buenos Aires', 'Argentina', -34.6943, -58.4593, '', 'http://en.wikipedia.org/wiki/Aut%C3%B3dromo_Oscar_Alfredo_G%C3%A1lvez');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (26, 'jerez', 'Circuito de Jerez', 'Jerez de la Frontera', 'Spain', 36.7083, -6.03417, '', 'http://en.wikipedia.org/wiki/Circuito_Permanente_de_Jerez');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (27, 'estoril', 'Aut_dromo do Estoril', 'Estoril', 'Portugal', 38.7506, -9.39417, '', 'http://en.wikipedia.org/wiki/Aut%C3%B3dromo_do_Estoril');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (28, 'okayama', 'Okayama International Circuit', 'Okayama', 'Japan', 34.915, 134.221, '', 'http://en.wikipedia.org/wiki/TI_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (29, 'adelaide', 'Adelaide Street Circuit', 'Adelaide', 'Australia', -34.9272, 138.617, '', 'http://en.wikipedia.org/wiki/Adelaide_Street_Circuit');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (30, 'kyalami', 'Kyalami', 'Midrand', 'South Africa', -25.9894, 28.0767, '', 'http://en.wikipedia.org/wiki/Kyalami');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (31, 'donington', 'Donington Park', 'Castle Donington', 'UK', 52.8306, -1.37528, '', 'http://en.wikipedia.org/wiki/Donington_Park');
INSERT INTO "circuits" ("circuitId", "circuitRef", "name", "location", "country", "lat", "lng", "alt", "url") VALUES (32, 'rodriguez', 'Aut_dromo Hermanos Rodr_guez', 'Mexico City', 'Mexico', 19.4042, -99.0907, '', 'http://en.wikipedia.org/wiki/Aut%C3%B3dromo_Hermanos_Rodr%C3%ADguez');
CREATE TABLE "constructorResults" (
"constructorResultsId" INTEGER PRIMARY KEY,
  "raceId" INTEGER,
  "constructorId" INTEGER,
  "points" REAL,
  "status" TEXT,
  FOREIGN KEY("constructorId") REFERENCES "constructors"("constructorId"),
  FOREIGN KEY("raceId") REFERENCES "races"("raceId")
);
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (1, 18, 1, 14.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (2, 18, 2, 8.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (3, 18, 3, 9.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (4, 18, 4, 5.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (5, 18, 5, 2.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (6, 18, 6, 1.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (7, 18, 7, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (8, 18, 8, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (9, 18, 9, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (10, 18, 10, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (11, 18, 11, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (12, 19, 6, 10.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (13, 19, 2, 11.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (14, 19, 1, 10.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (15, 19, 7, 5.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (16, 19, 9, 2.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (17, 19, 4, 1.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (18, 19, 11, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (19, 19, 10, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (20, 19, 3, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (21, 19, 8, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (22, 19, 5, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (23, 20, 6, 18.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (24, 20, 2, 11.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (25, 20, 1, 4.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (26, 20, 7, 3.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (27, 20, 9, 2.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (28, 20, 3, 1.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (29, 20, 4, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (30, 20, 11, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (31, 20, 10, 0.0, 'NULL');
INSERT INTO "constructorResults" ("constructorResultsId", "raceId", "constructorId", "points", "status") VALUES (32, 20, 5, 0.0, 'NULL');
CREATE TABLE "constructorStandings" (
	"constructorStandingsId" INTEGER PRIMARY KEY,
  "raceId" INTEGER,
  "constructorId" INTEGER,
  "points" REAL,
  "position" INTEGER,
  "positionText" TEXT,
  "wins" INTEGER,
  FOREIGN KEY("constructorId") REFERENCES "constructors"("constructorId"),
  FOREIGN KEY("raceId") REFERENCES "races"("raceId")
);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (1, 18, 1, 14.0, 1, '1', 1);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (2, 18, 2, 8.0, 3, '3', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (3, 18, 3, 9.0, 2, '2', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (4, 18, 4, 5.0, 4, '4', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (5, 18, 5, 2.0, 5, '5', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (6, 18, 6, 1.0, 6, '6', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (7, 19, 1, 24.0, 1, '1', 1);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (8, 19, 2, 19.0, 2, '2', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (9, 19, 3, 9.0, 4, '4', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (10, 19, 4, 6.0, 5, '5', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (11, 19, 5, 2.0, 8, '8', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (12, 19, 6, 11.0, 3, '3', 1);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (13, 19, 7, 5.0, 6, '6', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (14, 19, 9, 2.0, 7, '7', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (15, 19, 11, 0.0, 9, '9', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (16, 19, 10, 0.0, 10, '10', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (17, 19, 8, 0.0, 11, '11', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (18, 20, 1, 28.0, 3, '3', 1);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (19, 20, 2, 30.0, 1, '1', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (20, 20, 3, 10.0, 4, '4', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (21, 20, 4, 6.0, 6, '6', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (22, 20, 5, 2.0, 8, '8', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (23, 20, 6, 29.0, 2, '2', 2);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (24, 20, 7, 8.0, 5, '5', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (25, 20, 9, 4.0, 7, '7', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (26, 20, 11, 0.0, 9, '9', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (27, 20, 10, 0.0, 10, '10', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (28, 20, 8, 0.0, 11, '11', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (29, 21, 1, 34.0, 3, '3', 1);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (30, 21, 2, 35.0, 2, '2', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (31, 21, 3, 12.0, 4, '4', 0);
INSERT INTO "constructorStandings" ("constructorStandingsId", "raceId", "constructorId", "points", "position", "positionText", "wins") VALUES (32, 21, 4, 6.0, 7, '7', 0);
CREATE TABLE "constructors" (
	"constructorId" INTEGER PRIMARY KEY,
  "constructorRef" TEXT,
  "name" TEXT,
  "nationality" TEXT,
  "url" TEXT
);
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (1, 'mclaren', 'McLaren', 'British', 'http://en.wikipedia.org/wiki/McLaren');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (2, 'bmw_sauber', 'BMW Sauber', 'German', 'http://en.wikipedia.org/wiki/BMW_Sauber');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (3, 'williams', 'Williams', 'British', 'http://en.wikipedia.org/wiki/Williams_Grand_Prix_Engineering');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (4, 'renault', 'Renault', 'French', 'http://en.wikipedia.org/wiki/Renault_F1');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (5, 'toro_rosso', 'Toro Rosso', 'Italian', 'http://en.wikipedia.org/wiki/Scuderia_Toro_Rosso');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (6, 'ferrari', 'Ferrari', 'Italian', 'http://en.wikipedia.org/wiki/Scuderia_Ferrari');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (7, 'toyota', 'Toyota', 'Japanese', 'http://en.wikipedia.org/wiki/Toyota_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (8, 'super_aguri', 'Super Aguri', 'Japanese', 'http://en.wikipedia.org/wiki/Super_Aguri_F1');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (9, 'red_bull', 'Red Bull', 'Austrian', 'http://en.wikipedia.org/wiki/Red_Bull_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (10, 'force_india', 'Force India', 'Indian', 'http://en.wikipedia.org/wiki/Force_India');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (11, 'honda', 'Honda', 'Japanese', 'http://en.wikipedia.org/wiki/Honda_Racing_F1');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (12, 'spyker', 'Spyker', 'Dutch', 'http://en.wikipedia.org/wiki/Spyker_F1');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (13, 'mf1', 'MF1', 'Russian', 'http://en.wikipedia.org/wiki/Midland_F1_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (14, 'spyker_mf1', 'Spyker MF1', 'Dutch', 'http://en.wikipedia.org/wiki/Midland_F1_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (15, 'sauber', 'Sauber', 'Swiss', 'http://en.wikipedia.org/wiki/Sauber');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (16, 'bar', 'BAR', 'British', 'http://en.wikipedia.org/wiki/British_American_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (17, 'jordan', 'Jordan', 'Irish', 'http://en.wikipedia.org/wiki/Jordan_Grand_Prix');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (18, 'minardi', 'Minardi', 'Italian', 'http://en.wikipedia.org/wiki/Minardi');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (19, 'jaguar', 'Jaguar', 'British', 'http://en.wikipedia.org/wiki/Jaguar_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (20, 'prost', 'Prost', 'French', 'http://en.wikipedia.org/wiki/Prost_Grand_Prix');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (21, 'arrows', 'Arrows', 'British', 'http://en.wikipedia.org/wiki/Arrows_Grand_Prix_International');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (22, 'benetton', 'Benetton', 'Italian', 'http://en.wikipedia.org/wiki/Benetton_Formula');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (23, 'brawn', 'Brawn', 'British', 'http://en.wikipedia.org/wiki/Brawn_GP');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (24, 'stewart', 'Stewart', 'British', 'http://en.wikipedia.org/wiki/Stewart_Grand_Prix');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (25, 'tyrrell', 'Tyrrell', 'British', 'http://en.wikipedia.org/wiki/Tyrrell_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (26, 'lola', 'Lola', 'British', 'http://en.wikipedia.org/wiki/MasterCard_Lola');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (27, 'ligier', 'Ligier', 'French', 'http://en.wikipedia.org/wiki/Ligier');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (28, 'forti', 'Forti', 'Italian', 'http://en.wikipedia.org/wiki/Forti');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (29, 'footwork', 'Footwork', 'British', 'http://en.wikipedia.org/wiki/Footwork_Arrows');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (30, 'pacific', 'Pacific', 'British', 'http://en.wikipedia.org/wiki/Pacific_Racing');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (31, 'simtek', 'Simtek', 'British', 'http://en.wikipedia.org/wiki/Simtek');
INSERT INTO "constructors" ("constructorId", "constructorRef", "name", "nationality", "url") VALUES (32, 'team_lotus', 'Team Lotus', 'British', 'http://en.wikipedia.org/wiki/Team_Lotus');
CREATE TABLE "driverStandings" (
"driverStandingsId" INTEGER PRIMARY KEY,
  "raceId" INTEGER,
  "driverId" INTEGER,
  "points" REAL,
  "position" INTEGER,
  "positionText" TEXT,
  "wins" INTEGER,
  FOREIGN KEY("raceId") REFERENCES "races"("raceId"),
  FOREIGN KEY ("driverId") REFERENCES "drivers"("driverId")
);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (1, 18, 1, 10.0, 1, '1', 1);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (2, 18, 2, 8.0, 2, '2', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (3, 18, 3, 6.0, 3, '3', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (4, 18, 4, 5.0, 4, '4', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (5, 18, 5, 4.0, 5, '5', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (6, 18, 6, 3.0, 6, '6', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (7, 18, 7, 2.0, 7, '7', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (8, 18, 8, 1.0, 8, '8', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (9, 19, 1, 14.0, 1, '1', 1);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (10, 19, 2, 11.0, 3, '3', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (11, 19, 3, 6.0, 6, '6', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (12, 19, 4, 6.0, 7, '7', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (13, 19, 5, 10.0, 4, '4', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (14, 19, 6, 3.0, 9, '9', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (15, 19, 7, 2.0, 10, '10', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (16, 19, 8, 11.0, 2, '2', 1);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (17, 19, 9, 8.0, 5, '5', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (18, 19, 15, 5.0, 8, '8', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (19, 19, 17, 2.0, 11, '11', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (20, 19, 14, 0.0, 12, '12', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (21, 19, 18, 0.0, 13, '13', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (22, 19, 12, 0.0, 14, '14', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (23, 19, 21, 0.0, 15, '15', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (24, 19, 22, 0.0, 16, '16', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (25, 19, 19, 0.0, 17, '17', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (26, 19, 11, 0.0, 18, '18', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (27, 20, 1, 14.0, 3, '3', 1);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (28, 20, 2, 16.0, 2, '2', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (29, 20, 3, 7.0, 8, '8', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (30, 20, 4, 6.0, 9, '9', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (31, 20, 5, 14.0, 5, '5', 0);
INSERT INTO "driverStandings" ("driverStandingsId", "raceId", "driverId", "points", "position", "positionText", "wins") VALUES (32, 20, 6, 3.0, 11, '11', 0);
CREATE TABLE "drivers" (
"driverId" INTEGER PRIMARY KEY,
  "driverRef" TEXT,
  "number" TEXT,
  "code" TEXT,
  "forename" TEXT,
  "surname" TEXT,
  "dob" TEXT,
  "nationality" TEXT,
  "url" TEXT
);
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (1, 'hamilton', '44', 'HAM', 'Lewis', 'Hamilton', '07/01/1985', 'British', 'http://en.wikipedia.org/wiki/Lewis_Hamilton');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (2, 'heidfeld', '', 'HEI', 'Nick', 'Heidfeld', '10/05/1977', 'German', 'http://en.wikipedia.org/wiki/Nick_Heidfeld');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (3, 'rosberg', '6', 'ROS', 'Nico', 'Rosberg', '27/06/1985', 'German', 'http://en.wikipedia.org/wiki/Nico_Rosberg');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (4, 'alonso', '14', 'ALO', 'Fernando', 'Alonso', '29/07/1981', 'Spanish', 'http://en.wikipedia.org/wiki/Fernando_Alonso');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (5, 'kovalainen', '', 'KOV', 'Heikki', 'Kovalainen', '19/10/1981', 'Finnish', 'http://en.wikipedia.org/wiki/Heikki_Kovalainen');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (6, 'nakajima', '', 'NAK', 'Kazuki', 'Nakajima', '11/01/1985', 'Japanese', 'http://en.wikipedia.org/wiki/Kazuki_Nakajima');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (7, 'bourdais', '', 'BOU', 'S̩bastien', 'Bourdais', '28/02/1979', 'French', 'http://en.wikipedia.org/wiki/S%C3%A9bastien_Bourdais');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (8, 'raikkonen', '7', 'RAI', 'Kimi', 'R�_ikk̦nen', '17/10/1979', 'Finnish', 'http://en.wikipedia.org/wiki/Kimi_R%C3%A4ikk%C3%B6nen');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (9, 'kubica', '', 'KUB', 'Robert', 'Kubica', '07/12/1984', 'Polish', 'http://en.wikipedia.org/wiki/Robert_Kubica');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (10, 'glock', '', 'GLO', 'Timo', 'Glock', '18/03/1982', 'German', 'http://en.wikipedia.org/wiki/Timo_Glock');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (11, 'sato', '', 'SAT', 'Takuma', 'Sato', '28/01/1977', 'Japanese', 'http://en.wikipedia.org/wiki/Takuma_Sato');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (12, 'piquet_jr', '', 'PIQ', 'Nelson', 'Piquet Jr.', '25/07/1985', 'Brazilian', 'http://en.wikipedia.org/wiki/Nelson_Piquet,_Jr.');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (13, 'massa', '19', 'MAS', 'Felipe', 'Massa', '25/04/1981', 'Brazilian', 'http://en.wikipedia.org/wiki/Felipe_Massa');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (14, 'coulthard', '', 'COU', 'David', 'Coulthard', '27/03/1971', 'British', 'http://en.wikipedia.org/wiki/David_Coulthard');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (15, 'trulli', '', 'TRU', 'Jarno', 'Trulli', '13/07/1974', 'Italian', 'http://en.wikipedia.org/wiki/Jarno_Trulli');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (16, 'sutil', '99', 'SUT', 'Adrian', 'Sutil', '11/01/1983', 'German', 'http://en.wikipedia.org/wiki/Adrian_Sutil');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (17, 'webber', '', 'WEB', 'Mark', 'Webber', '27/08/1976', 'Australian', 'http://en.wikipedia.org/wiki/Mark_Webber');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (18, 'button', '22', 'BUT', 'Jenson', 'Button', '19/01/1980', 'British', 'http://en.wikipedia.org/wiki/Jenson_Button');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (19, 'davidson', '', 'DAV', 'Anthony', 'Davidson', '18/04/1979', 'British', 'http://en.wikipedia.org/wiki/Anthony_Davidson');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (20, 'vettel', '5', 'VET', 'Sebastian', 'Vettel', '03/07/1987', 'German', 'http://en.wikipedia.org/wiki/Sebastian_Vettel');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (21, 'fisichella', '', 'FIS', 'Giancarlo', 'Fisichella', '14/01/1973', 'Italian', 'http://en.wikipedia.org/wiki/Giancarlo_Fisichella');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (22, 'barrichello', '', 'BAR', 'Rubens', 'Barrichello', '23/05/1972', 'Brazilian', 'http://en.wikipedia.org/wiki/Rubens_Barrichello');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (23, 'ralf_schumacher', '', 'SCH', 'Ralf', 'Schumacher', '30/06/1975', 'German', 'http://en.wikipedia.org/wiki/Ralf_Schumacher');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (24, 'liuzzi', '', 'LIU', 'Vitantonio', 'Liuzzi', '06/08/1980', 'Italian', 'http://en.wikipedia.org/wiki/Vitantonio_Liuzzi');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (25, 'wurz', '', 'WUR', 'Alexander', 'Wurz', '15/02/1974', 'Austrian', 'http://en.wikipedia.org/wiki/Alexander_Wurz');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (26, 'speed', '', 'SPE', 'Scott', 'Speed', '24/01/1983', 'American', 'http://en.wikipedia.org/wiki/Scott_Speed');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (27, 'albers', '', 'ALB', 'Christijan', 'Albers', '16/04/1979', 'Dutch', 'http://en.wikipedia.org/wiki/Christijan_Albers');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (28, 'markus_winkelhock', '', 'WIN', 'Markus', 'Winkelhock', '13/06/1980', 'German', 'http://en.wikipedia.org/wiki/Markus_Winkelhock');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (29, 'yamamoto', '', 'YAM', 'Sakon', 'Yamamoto', '09/07/1982', 'Japanese', 'http://en.wikipedia.org/wiki/Sakon_Yamamoto');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (30, 'michael_schumacher', '', 'MSC', 'Michael', 'Schumacher', '03/01/1969', 'German', 'http://en.wikipedia.org/wiki/Michael_Schumacher');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (31, 'montoya', '', 'MON', 'Juan', 'Pablo Montoya', '20/09/1975', 'Colombian', 'http://en.wikipedia.org/wiki/Juan_Pablo_Montoya');
INSERT INTO "drivers" ("driverId", "driverRef", "number", "code", "forename", "surname", "dob", "nationality", "url") VALUES (32, 'klien', '', 'KLI', 'Christian', 'Klien', '07/02/1983', 'Austrian', 'http://en.wikipedia.org/wiki/Christian_Klien');
CREATE TABLE "lapTimes" (
"raceId" INTEGER,
  "driverId" INTEGER,
  "lap" INTEGER,
  "position" INTEGER,
  "time" TEXT,
  "milliseconds" INTEGER,
  PRIMARY KEY("raceId", "driverId", "lap"),
  FOREIGN KEY("raceId") REFERENCES "races"("raceId"),
  FOREIGN KEY ("driverId") REFERENCES "drivers"("driverId")
);
CREATE TABLE "pitStops" (
"raceId" INTEGER,
  "driverId" INTEGER,
  "stop" INTEGER,
  "lap" INTEGER,
  "time" TEXT,
  "duration" TEXT,
  "milliseconds" INTEGER,
  PRIMARY KEY ("raceId", "driverId", "stop"),
  FOREIGN KEY("raceId") REFERENCES "races"("raceId"),
  FOREIGN KEY ("driverId") REFERENCES "drivers"("driverId")
);
CREATE TABLE "qualifying" (
"qualifyId" INTEGER PRIMARY KEY,
  "raceId" INTEGER,
  "driverId" INTEGER,
  "constructorId" INTEGER,
  "number" INTEGER,
  "position" INTEGER,
  "q1" TEXT,
  "q2" TEXT,
  "q3" TEXT,
  FOREIGN KEY("constructorId") REFERENCES "constructors"("constructorId"),
  FOREIGN KEY("raceId") REFERENCES "races"("raceId"),
  FOREIGN KEY ("driverId") REFERENCES "drivers"("driverId")
);
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (1, 18, 1, 1, 22, 1, '1:26.572', '1:25.187', '1:26.714');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (2, 18, 9, 2, 4, 2, '1:26.103', '1:25.315', '1:26.869');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (3, 18, 5, 1, 23, 3, '1:25.664', '1:25.452', '1:27.079');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (4, 18, 13, 6, 2, 4, '1:25.994', '1:25.691', '1:27.178');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (5, 18, 2, 2, 3, 5, '1:25.960', '1:25.518', '1:27.236');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (6, 18, 15, 7, 11, 6, '1:26.427', '1:26.101', '1:28.527');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (7, 18, 3, 3, 7, 7, '1:26.295', '1:26.059', '1:28.687');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (8, 18, 14, 9, 9, 8, '1:26.381', '1:26.063', '1:29.041');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (9, 18, 10, 7, 12, 9, '1:26.919', '1:26.164', '1:29.593');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (10, 18, 20, 5, 15, 10, '1:26.702', '1:25.842', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (11, 18, 22, 11, 17, 11, '1:26.369', '1:26.173', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (12, 18, 4, 4, 5, 12, '1:26.907', '1:26.188', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (13, 18, 18, 11, 16, 13, '1:26.712', '1:26.259', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (14, 18, 6, 3, 8, 14, '1:26.891', '1:26.413', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (15, 18, 17, 9, 10, 15, '1:26.914', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (16, 18, 8, 6, 1, 16, '1:26.140', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (17, 18, 21, 10, 21, 17, '1:27.207', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (18, 18, 7, 5, 14, 18, '1:27.446', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (19, 18, 16, 10, 20, 19, '1:27.859', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (20, 18, 11, 8, 18, 20, '1:28.208', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (21, 18, 12, 4, 6, 21, '1:28.330', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (22, 18, 19, 8, 19, 22, '1:29.059', '', 'NULL');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (23, 19, 13, 6, 2, 1, '1:35.347', '1:34.412', '1:35.748');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (24, 19, 8, 6, 1, 2, '1:35.645', '1:34.188', '1:36.230');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (25, 19, 5, 1, 23, 3, '1:35.227', '1:34.759', '1:36.613');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (26, 19, 1, 1, 22, 4, '1:35.392', '1:34.627', '1:36.709');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (27, 19, 15, 7, 11, 5, '1:35.205', '1:34.960', '1:36.711');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (28, 19, 9, 2, 4, 6, '1:35.794', '1:34.811', '1:36.727');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (29, 19, 2, 2, 3, 7, '1:35.729', '1:34.648', '1:36.753');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (30, 19, 17, 9, 10, 8, '1:35.440', '1:34.967', '1:37.009');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (31, 19, 4, 4, 5, 9, '1:35.983', '1:35.140', '1:38.450');
INSERT INTO "qualifying" ("qualifyId", "raceId", "driverId", "constructorId", "number", "position", "q1", "q2", "q3") VALUES (32, 19, 10, 7, 12, 10, '1:35.891', '1:35.000', '1:39.656');
CREATE TABLE "races" (
"raceId" INTEGER PRIMARY KEY,
  "year" INTEGER,
  "round" INTEGER,
  "circuitId" INTEGER,
  "name" TEXT,
  "date" TEXT,
  "time" TEXT,
  "url" TEXT,
  FOREIGN KEY ("circuitId") REFERENCES "circuits"("circuitId")
);
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (1, 2009, 1, 1, 'Australian Grand Prix', '2009-03-29', '06:00:00', 'http://en.wikipedia.org/wiki/2009_Australian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (2, 2009, 2, 2, 'Malaysian Grand Prix', '2009-04-05', '09:00:00', 'http://en.wikipedia.org/wiki/2009_Malaysian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (3, 2009, 3, 17, 'Chinese Grand Prix', '2009-04-19', '07:00:00', 'http://en.wikipedia.org/wiki/2009_Chinese_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (4, 2009, 4, 3, 'Bahrain Grand Prix', '2009-04-26', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Bahrain_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (5, 2009, 5, 4, 'Spanish Grand Prix', '2009-05-10', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Spanish_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (6, 2009, 6, 6, 'Monaco Grand Prix', '2009-05-24', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Monaco_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (7, 2009, 7, 5, 'Turkish Grand Prix', '2009-06-07', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Turkish_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (8, 2009, 8, 9, 'British Grand Prix', '2009-06-21', '12:00:00', 'http://en.wikipedia.org/wiki/2009_British_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (9, 2009, 9, 20, 'German Grand Prix', '2009-07-12', '12:00:00', 'http://en.wikipedia.org/wiki/2009_German_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (10, 2009, 10, 11, 'Hungarian Grand Prix', '2009-07-26', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Hungarian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (11, 2009, 11, 12, 'European Grand Prix', '2009-08-23', '12:00:00', 'http://en.wikipedia.org/wiki/2009_European_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (12, 2009, 12, 13, 'Belgian Grand Prix', '2009-08-30', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Belgian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (13, 2009, 13, 14, 'Italian Grand Prix', '2009-09-13', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Italian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (14, 2009, 14, 15, 'Singapore Grand Prix', '2009-09-27', '12:00:00', 'http://en.wikipedia.org/wiki/2009_Singapore_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (15, 2009, 15, 22, 'Japanese Grand Prix', '2009-10-04', '05:00:00', 'http://en.wikipedia.org/wiki/2009_Japanese_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (16, 2009, 16, 18, 'Brazilian Grand Prix', '2009-10-18', '16:00:00', 'http://en.wikipedia.org/wiki/2009_Brazilian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (17, 2009, 17, 24, 'Abu Dhabi Grand Prix', '2009-11-01', '11:00:00', 'http://en.wikipedia.org/wiki/2009_Abu_Dhabi_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (18, 2008, 1, 1, 'Australian Grand Prix', '2008-03-16', '04:30:00', 'http://en.wikipedia.org/wiki/2008_Australian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (19, 2008, 2, 2, 'Malaysian Grand Prix', '2008-03-23', '07:00:00', 'http://en.wikipedia.org/wiki/2008_Malaysian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (20, 2008, 3, 3, 'Bahrain Grand Prix', '2008-04-06', '11:30:00', 'http://en.wikipedia.org/wiki/2008_Bahrain_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (21, 2008, 4, 4, 'Spanish Grand Prix', '2008-04-27', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Spanish_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (22, 2008, 5, 5, 'Turkish Grand Prix', '2008-05-11', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Turkish_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (23, 2008, 6, 6, 'Monaco Grand Prix', '2008-05-25', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Monaco_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (24, 2008, 7, 7, 'Canadian Grand Prix', '2008-06-08', '17:00:00', 'http://en.wikipedia.org/wiki/2008_Canadian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (25, 2008, 8, 8, 'French Grand Prix', '2008-06-22', '12:00:00', 'http://en.wikipedia.org/wiki/2008_French_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (26, 2008, 9, 9, 'British Grand Prix', '2008-07-06', '12:00:00', 'http://en.wikipedia.org/wiki/2008_British_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (27, 2008, 10, 10, 'German Grand Prix', '2008-07-20', '12:00:00', 'http://en.wikipedia.org/wiki/2008_German_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (28, 2008, 11, 11, 'Hungarian Grand Prix', '2008-08-03', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Hungarian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (29, 2008, 12, 12, 'European Grand Prix', '2008-08-24', '12:00:00', 'http://en.wikipedia.org/wiki/2008_European_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (30, 2008, 13, 13, 'Belgian Grand Prix', '2008-09-07', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Belgian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (31, 2008, 14, 14, 'Italian Grand Prix', '2008-09-14', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Italian_Grand_Prix');
INSERT INTO "races" ("raceId", "year", "round", "circuitId", "name", "date", "time", "url") VALUES (32, 2008, 15, 15, 'Singapore Grand Prix', '2008-09-28', '12:00:00', 'http://en.wikipedia.org/wiki/2008_Singapore_Grand_Prix');
CREATE TABLE "results" (
"resultId" INTEGER PRIMARY KEY,
  "raceId" INTEGER,
  "driverId" INTEGER,
  "constructorId" INTEGER,
  "number" INTEGER,
  "grid" INTEGER,
  "position" TEXT,
  "positionText" TEXT,
  "positionOrder" INTEGER,
  "points" REAL,
  "laps" TEXT,
  "time" TEXT,
  "milliseconds" TEXT,
  "fastestLap" TEXT,
  "rank" TEXT,
  "fastestLapTime" TEXT,
  "fastestLapSpeed" TEXT,
  "statusId" INTEGER,
  FOREIGN KEY("constructorId") REFERENCES "constructors"("constructorId"),
  FOREIGN KEY("raceId") REFERENCES "races"("raceId"),
  FOREIGN KEY ("driverId") REFERENCES "drivers"("driverId")
);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (1, 18, 1, 1, 22, 1, '1', '1', 1, 10.0, '58', '34:50.6', '5690616', '39', '2', '01:27.5', '218.3', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (2, 18, 2, 2, 3, 5, '2', '2', 2, 8.0, '58', '5.478', '5696094', '41', '3', '01:27.7', '217.586', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (3, 18, 3, 3, 7, 7, '3', '3', 3, 6.0, '58', '8.163', '5698779', '41', '5', '01:28.1', '216.719', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (4, 18, 4, 4, 5, 11, '4', '4', 4, 5.0, '58', '17.181', '5707797', '58', '7', '01:28.6', '215.464', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (5, 18, 5, 1, 23, 3, '5', '5', 5, 4.0, '58', '18.014', '5708630', '43', '1', '01:27.4', '218.385', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (6, 18, 6, 3, 8, 13, '6', '6', 6, 3.0, '57', '', '', '50', '14', '01:29.6', '212.974', 11);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (7, 18, 7, 5, 14, 17, '7', '7', 7, 2.0, '55', '', '', '22', '12', '01:29.5', '213.224', 5);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (8, 18, 8, 6, 1, 15, '8', '8', 8, 1.0, '53', '', '', '20', '4', '01:27.9', '217.18', 5);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (9, 18, 9, 2, 4, 2, '', 'R', 9, 0.0, '47', '', '', '15', '9', '01:28.8', '215.1', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (10, 18, 10, 7, 12, 18, '', 'R', 10, 0.0, '43', '', '', '23', '13', '01:29.6', '213.166', 3);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (11, 18, 11, 8, 18, 19, '', 'R', 11, 0.0, '32', '', '', '24', '15', '01:30.9', '210.038', 7);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (12, 18, 12, 4, 6, 20, '', 'R', 12, 0.0, '30', '', '', '20', '16', '01:31.4', '208.907', 8);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (13, 18, 13, 6, 2, 4, '', 'R', 13, 0.0, '29', '', '', '23', '6', '01:28.2', '216.51', 5);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (14, 18, 14, 9, 9, 8, '', 'R', 14, 0.0, '25', '', '', '21', '11', '01:29.5', '213.3', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (15, 18, 15, 7, 11, 6, '', 'R', 15, 0.0, '19', '', '', '18', '10', '01:29.3', '213.758', 10);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (16, 18, 16, 10, 20, 22, '', 'R', 16, 0.0, '8', '', '', '8', '17', '01:32.0', '207.461', 9);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (17, 18, 17, 9, 10, 14, '', 'R', 17, 0.0, '0', '', '', '', '', '', '', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (18, 18, 18, 11, 16, 12, '', 'R', 18, 0.0, '0', '', '', '', '', '', '', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (19, 18, 19, 8, 19, 21, '', 'R', 19, 0.0, '0', '', '', '', '', '', '', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (20, 18, 20, 5, 15, 9, '', 'R', 20, 0.0, '0', '', '', '', '', '', '', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (21, 18, 21, 10, 21, 16, '', 'R', 21, 0.0, '0', '', '', '', '', '', '', 4);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (22, 18, 22, 11, 17, 10, '', 'D', 22, 0.0, '58', '', '', '44', '8', '01:28.7', '215.141', 2);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (23, 19, 8, 6, 1, 2, '1', '1', 1, 10.0, '56', '31:18.6', '5478555', '37', '2', '01:35.4', '209.158', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (24, 19, 9, 2, 4, 4, '2', '2', 2, 8.0, '56', '19.57', '5498125', '39', '6', '01:35.9', '208.033', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (25, 19, 5, 1, 23, 8, '3', '3', 3, 6.0, '56', '38.45', '5517005', '19', '7', '01:35.9', '208.031', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (26, 19, 15, 7, 11, 3, '4', '4', 4, 5.0, '56', '45.832', '5524387', '53', '8', '01:36.1', '207.715', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (27, 19, 1, 1, 22, 9, '5', '5', 5, 4.0, '56', '46.548', '5525103', '53', '3', '01:35.5', '209.033', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (28, 19, 2, 2, 3, 5, '6', '6', 6, 3.0, '56', '49.833', '5528388', '55', '1', '01:35.4', '209.244', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (29, 19, 17, 9, 10, 6, '7', '7', 7, 2.0, '56', '+1:08.130', '5546685', '53', '12', '01:36.7', '206.366', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (30, 19, 4, 4, 5, 7, '8', '8', 8, 1.0, '56', '+1:10.041', '5548596', '40', '10', '01:36.3', '207.24', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (31, 19, 14, 9, 9, 12, '9', '9', 9, 0.0, '56', '+1:16.220', '5554775', '55', '9', '01:36.2', '207.417', 1);
INSERT INTO "results" ("resultId", "raceId", "driverId", "constructorId", "number", "grid", "position", "positionText", "positionOrder", "points", "laps", "time", "milliseconds", "fastestLap", "rank", "fastestLapTime", "fastestLapSpeed", "statusId") VALUES (32, 19, 18, 11, 16, 11, '10', '10', 10, 0.0, '56', '+1:26.214', '5564769', '56', '4', '01:35.7', '208.481', 1);
CREATE TABLE "seasons" (
"year" INTEGER PRIMARY KEY,
  "url" TEXT
);
INSERT INTO "seasons" ("year", "url") VALUES (1950, 'http://en.wikipedia.org/wiki/1950_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1951, 'http://en.wikipedia.org/wiki/1951_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1952, 'http://en.wikipedia.org/wiki/1952_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1953, 'http://en.wikipedia.org/wiki/1953_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1954, 'http://en.wikipedia.org/wiki/1954_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1955, 'http://en.wikipedia.org/wiki/1955_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1956, 'http://en.wikipedia.org/wiki/1956_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1957, 'http://en.wikipedia.org/wiki/1957_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1958, 'http://en.wikipedia.org/wiki/1958_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1959, 'http://en.wikipedia.org/wiki/1959_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1960, 'http://en.wikipedia.org/wiki/1960_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1961, 'http://en.wikipedia.org/wiki/1961_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1962, 'http://en.wikipedia.org/wiki/1962_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1963, 'http://en.wikipedia.org/wiki/1963_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1964, 'http://en.wikipedia.org/wiki/1964_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1965, 'http://en.wikipedia.org/wiki/1965_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1966, 'http://en.wikipedia.org/wiki/1966_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1967, 'http://en.wikipedia.org/wiki/1967_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1968, 'http://en.wikipedia.org/wiki/1968_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1969, 'http://en.wikipedia.org/wiki/1969_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1970, 'http://en.wikipedia.org/wiki/1970_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1971, 'http://en.wikipedia.org/wiki/1971_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1972, 'http://en.wikipedia.org/wiki/1972_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1973, 'http://en.wikipedia.org/wiki/1973_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1974, 'http://en.wikipedia.org/wiki/1974_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1975, 'http://en.wikipedia.org/wiki/1975_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1976, 'http://en.wikipedia.org/wiki/1976_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1977, 'http://en.wikipedia.org/wiki/1977_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1978, 'http://en.wikipedia.org/wiki/1978_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1979, 'http://en.wikipedia.org/wiki/1979_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1980, 'http://en.wikipedia.org/wiki/1980_Formula_One_season');
INSERT INTO "seasons" ("year", "url") VALUES (1981, 'http://en.wikipedia.org/wiki/1981_Formula_One_season');
CREATE TABLE "status" (
"statusId" INTEGER PRIMARY KEY,
  "status" TEXT
);
INSERT INTO "status" ("statusId", "status") VALUES (1, 'Finished');
INSERT INTO "status" ("statusId", "status") VALUES (2, 'Disqualified');
INSERT INTO "status" ("statusId", "status") VALUES (3, 'Accident');
INSERT INTO "status" ("statusId", "status") VALUES (4, 'Collision');
INSERT INTO "status" ("statusId", "status") VALUES (5, 'Engine');
INSERT INTO "status" ("statusId", "status") VALUES (6, 'Gearbox');
INSERT INTO "status" ("statusId", "status") VALUES (7, 'Transmission');
INSERT INTO "status" ("statusId", "status") VALUES (8, 'Clutch');
INSERT INTO "status" ("statusId", "status") VALUES (9, 'Hydraulics');
INSERT INTO "status" ("statusId", "status") VALUES (10, 'Electrical');
INSERT INTO "status" ("statusId", "status") VALUES (11, '+1 Lap');
INSERT INTO "status" ("statusId", "status") VALUES (12, '+2 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (13, '+3 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (14, '+4 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (15, '+5 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (16, '+6 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (17, '+7 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (18, '+8 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (19, '+9 Laps');
INSERT INTO "status" ("statusId", "status") VALUES (20, 'Spun off');
INSERT INTO "status" ("statusId", "status") VALUES (21, 'Radiator');
INSERT INTO "status" ("statusId", "status") VALUES (22, 'Suspension');
INSERT INTO "status" ("statusId", "status") VALUES (23, 'Brakes');
INSERT INTO "status" ("statusId", "status") VALUES (24, 'Differential');
INSERT INTO "status" ("statusId", "status") VALUES (25, 'Overheating');
INSERT INTO "status" ("statusId", "status") VALUES (26, 'Mechanical');
INSERT INTO "status" ("statusId", "status") VALUES (27, 'Tyre');
INSERT INTO "status" ("statusId", "status") VALUES (28, 'Driver Seat');
INSERT INTO "status" ("statusId", "status") VALUES (29, 'Puncture');
INSERT INTO "status" ("statusId", "status") VALUES (30, 'Driveshaft');
INSERT INTO "status" ("statusId", "status") VALUES (31, 'Retired');
INSERT INTO "status" ("statusId", "status") VALUES (32, 'Fuel pressure');
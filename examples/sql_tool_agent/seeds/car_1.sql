PRAGMA foreign_keys=OFF;
CREATE TABLE "car_makers" ( 
	"Id" INTEGER PRIMARY KEY, 
	"Maker" TEXT, 
	"FullName" TEXT, 
	"Country" TEXT,
	FOREIGN KEY (Country) REFERENCES countries(CountryId)
);
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (1, 'amc', 'American Motor Company', '1');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (2, 'volkswagen', 'Volkswagen', '2');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (3, 'bmw', 'BMW', '2');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (4, 'gm', 'General Motors', '1');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (5, 'ford', 'Ford Motor Company', '1');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (6, 'chrysler', 'Chrysler', '1');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (7, 'citroen', 'Citroen', '3');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (8, 'nissan', 'Nissan Motors', '4');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (9, 'fiat', 'Fiat', '5');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (11, 'honda', 'Honda', '4');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (12, 'mazda', 'Mazda', '4');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (13, 'daimler benz', 'Daimler Benz', '2');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (14, 'opel', 'Opel', '2');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (15, 'peugeaut', 'Peugeaut', '3');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (16, 'renault', 'Renault', '3');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (17, 'saab', 'Saab', '6');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (18, 'subaru', 'Subaru', '4');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (19, 'toyota', 'Toyota', '4');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (20, 'triumph', 'Triumph', '7');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (21, 'volvo', 'Volvo', '6');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (22, 'kia', 'Kia Motors', '8');
INSERT INTO "car_makers" ("Id", "Maker", "FullName", "Country") VALUES (23, 'hyundai', 'Hyundai', '8');
CREATE TABLE "car_names" ( 
	"MakeId" INTEGER PRIMARY KEY, 
	"Model" TEXT, 
	"Make" TEXT,
	FOREIGN KEY (Model) REFERENCES model_list (Model)
);
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (1, 'chevrolet', 'chevrolet chevelle malibu');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (2, 'buick', 'buick skylark 320');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (3, 'plymouth', 'plymouth satellite');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (4, 'amc', 'amc rebel sst');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (5, 'ford', 'ford torino');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (6, 'ford', 'ford galaxie 500');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (7, 'chevrolet', 'chevrolet impala');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (8, 'plymouth', 'plymouth fury iii');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (9, 'pontiac', 'pontiac catalina');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (10, 'amc', 'amc ambassador dpl');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (11, 'citroen', 'citroen ds-21 pallas');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (12, 'chevrolet', 'chevrolet chevelle concours (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (13, 'ford', 'ford torino (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (14, 'plymouth', 'plymouth satellite (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (15, 'amc', 'amc rebel sst (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (16, 'dodge', 'dodge challenger se');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (17, 'plymouth', 'plymouth cuda 340');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (18, 'ford', 'ford mustang boss 302');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (19, 'chevrolet', 'chevrolet monte carlo');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (20, 'buick', 'buick estate wagon (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (21, 'toyota', 'toyota corona mark ii');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (22, 'plymouth', 'plymouth duster');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (23, 'amc', 'amc hornet');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (24, 'ford', 'ford maverick');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (25, 'datsun', 'datsun pl510');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (26, 'volkswagen', 'volkswagen 1131 deluxe sedan');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (27, 'peugeot', 'peugeot 504');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (28, 'audi', 'audi 100 ls');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (29, 'saab', 'saab 99e');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (30, 'bmw', 'bmw 2002');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (31, 'amc', 'amc gremlin');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (32, 'ford', 'ford f250');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (33, 'chevrolet', 'chevy c20');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (34, 'dodge', 'dodge d200');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (35, 'hi', 'hi 1200d');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (36, 'datsun', 'datsun pl510');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (37, 'chevrolet', 'chevrolet vega 2300');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (38, 'toyota', 'toyota corona');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (39, 'ford', 'ford pinto');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (40, 'volkswagen', 'volkswagen super beetle 117');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (41, 'amc', 'amc gremlin');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (42, 'plymouth', 'plymouth satellite custom');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (43, 'chevrolet', 'chevrolet chevelle malibu');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (44, 'ford', 'ford torino 500');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (45, 'amc', 'amc matador');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (46, 'chevrolet', 'chevrolet impala');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (47, 'pontiac', 'pontiac catalina brougham');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (48, 'ford', 'ford galaxie 500');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (49, 'plymouth', 'plymouth fury iii');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (50, 'dodge', 'dodge monaco (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (51, 'ford', 'ford country squire (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (52, 'pontiac', 'pontiac safari (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (53, 'amc', 'amc hornet sportabout (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (54, 'chevrolet', 'chevrolet vega (sw)');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (55, 'pontiac', 'pontiac firebird');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (56, 'ford', 'ford mustang');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (57, 'mercury', 'mercury capri 2000');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (58, 'opel', 'opel 1900');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (59, 'peugeot', 'peugeot 304');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (60, 'fiat', 'fiat 124b');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (61, 'toyota', 'toyota corolla 1200');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (62, 'datsun', 'datsun 1200');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (63, 'volkswagen', 'volkswagen model 111');
INSERT INTO "car_names" ("MakeId", "Model", "Make") VALUES (64, 'plymouth', 'plymouth cricket');
CREATE TABLE "cars_data" (
	"Id" INTEGER PRIMARY KEY, 
	"MPG" TEXT, 
	"Cylinders" INTEGER, 
	"Edispl" REAL, 
	"Horsepower" TEXT, 
	"Weight" INTEGER, 
	"Accelerate" REAL, 
	"Year" INTEGER,
	FOREIGN KEY (Id) REFERENCES car_names (MakeId)
);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (1, '18', 8, 307.0, '130', 3504, 12.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (2, '15', 8, 350.0, '165', 3693, 11.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (3, '18', 8, 318.0, '150', 3436, 11.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (4, '16', 8, 304.0, '150', 3433, 12.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (5, '17', 8, 302.0, '140', 3449, 10.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (6, '15', 8, 429.0, '198', 4341, 10.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (7, '14', 8, 454.0, '220', 4354, 9.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (8, '14', 8, 440.0, '215', 4312, 8.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (9, '14', 8, 455.0, '225', 4425, 10.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (10, '15', 8, 390.0, '190', 3850, 8.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (11, 'null', 4, 133.0, '115', 3090, 17.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (12, 'null', 8, 350.0, '165', 4142, 11.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (13, 'null', 8, 351.0, '153', 4034, 11.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (14, 'null', 8, 383.0, '175', 4166, 10.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (15, 'null', 8, 360.0, '175', 3850, 11.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (16, '15', 8, 383.0, '170', 3563, 10.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (17, '14', 8, 340.0, '160', 3609, 8.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (18, 'null', 8, 302.0, '140', 3353, 8.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (19, '15', 8, 400.0, '150', 3761, 9.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (20, '14', 8, 455.0, '225', 3086, 10.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (21, '24', 4, 113.0, '95', 2372, 15.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (22, '22', 6, 198.0, '95', 2833, 15.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (23, '18', 6, 199.0, '97', 2774, 15.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (24, '21', 6, 200.0, '85', 2587, 16.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (25, '27', 4, 97.0, '88', 2130, 14.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (26, '26', 4, 97.0, '46', 1835, 20.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (27, '25', 4, 110.0, '87', 2672, 17.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (28, '24', 4, 107.0, '90', 2430, 14.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (29, '25', 4, 104.0, '95', 2375, 17.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (30, '26', 4, 121.0, '113', 2234, 12.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (31, '21', 6, 199.0, '90', 2648, 15.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (32, '10', 8, 360.0, '215', 4615, 14.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (33, '10', 8, 307.0, '200', 4376, 15.0, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (34, '11', 8, 318.0, '210', 4382, 13.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (35, '9', 8, 304.0, '193', 4732, 18.5, 1970);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (36, '27', 4, 97.0, '88', 2130, 14.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (37, '28', 4, 140.0, '90', 2264, 15.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (38, '25', 4, 113.0, '95', 2228, 14.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (39, '25', 4, 98.0, 'null', 2046, 19.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (40, 'null', 4, 97.0, '48', 1978, 20.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (41, '19', 6, 232.0, '100', 2634, 13.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (42, '16', 6, 225.0, '105', 3439, 15.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (43, '17', 6, 250.0, '100', 3329, 15.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (44, '19', 6, 250.0, '88', 3302, 15.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (45, '18', 6, 232.0, '100', 3288, 15.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (46, '14', 8, 350.0, '165', 4209, 12.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (47, '14', 8, 400.0, '175', 4464, 11.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (48, '14', 8, 351.0, '153', 4154, 13.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (49, '14', 8, 318.0, '150', 4096, 13.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (50, '12', 8, 383.0, '180', 4955, 11.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (51, '13', 8, 400.0, '170', 4746, 12.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (52, '13', 8, 400.0, '175', 5140, 12.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (53, '18', 6, 258.0, '110', 2962, 13.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (54, '22', 4, 140.0, '72', 2408, 19.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (55, '19', 6, 250.0, '100', 3282, 15.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (56, '18', 6, 250.0, '88', 3139, 14.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (57, '23', 4, 122.0, '86', 2220, 14.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (58, '28', 4, 116.0, '90', 2123, 14.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (59, '30', 4, 79.0, '70', 2074, 19.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (60, '30', 4, 88.0, '76', 2065, 14.5, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (61, '31', 4, 71.0, '65', 1773, 19.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (62, '35', 4, 72.0, '69', 1613, 18.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (63, '27', 4, 97.0, '60', 1834, 19.0, 1971);
INSERT INTO "cars_data" ("Id", "MPG", "Cylinders", "Edispl", "Horsepower", "Weight", "Accelerate", "Year") VALUES (64, '26', 4, 91.0, '70', 1955, 20.5, 1971);
CREATE TABLE "continents" ( 
	"ContId" INTEGER PRIMARY KEY, 
	"Continent" TEXT 
);
INSERT INTO "continents" ("ContId", "Continent") VALUES (1, 'america');
INSERT INTO "continents" ("ContId", "Continent") VALUES (2, 'europe');
INSERT INTO "continents" ("ContId", "Continent") VALUES (3, 'asia');
INSERT INTO "continents" ("ContId", "Continent") VALUES (4, 'africa');
INSERT INTO "continents" ("ContId", "Continent") VALUES (5, 'australia');
CREATE TABLE "countries" (
	"CountryId" INTEGER PRIMARY KEY, 
	"CountryName" TEXT, 
	"Continent" INTEGER,
	FOREIGN KEY (Continent) REFERENCES continents(ContId)
);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (1, 'usa', 1);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (2, 'germany', 2);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (3, 'france', 2);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (4, 'japan', 3);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (5, 'italy', 2);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (6, 'sweden', 2);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (7, 'uk', 2);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (8, 'korea', 3);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (9, 'russia', 2);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (10, 'nigeria', 4);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (11, 'australia', 5);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (12, 'new zealand', 5);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (13, 'egypt', 4);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (14, 'mexico', 1);
INSERT INTO "countries" ("CountryId", "CountryName", "Continent") VALUES (15, 'brazil', 1);
CREATE TABLE "model_list" ( 
	"ModelId" INTEGER PRIMARY KEY, 
	"Maker" INTEGER, 
	"Model" TEXT UNIQUE,
	FOREIGN KEY (Maker) REFERENCES car_makers (Id)

);
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (1, 1, 'amc');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (2, 2, 'audi');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (3, 3, 'bmw');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (4, 4, 'buick');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (5, 4, 'cadillac');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (6, 5, 'capri');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (7, 4, 'chevrolet');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (8, 6, 'chrysler');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (9, 7, 'citroen');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (10, 8, 'datsun');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (11, 6, 'dodge');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (12, 9, 'fiat');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (13, 5, 'ford');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (14, 10, 'hi');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (15, 11, 'honda');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (16, 12, 'mazda');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (17, 13, 'mercedes');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (18, 13, 'mercedes-benz');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (19, 5, 'mercury');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (20, 8, 'nissan');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (21, 4, 'oldsmobile');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (22, 14, 'opel');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (23, 15, 'peugeot');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (24, 6, 'plymouth');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (25, 4, 'pontiac');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (26, 16, 'renault');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (27, 17, 'saab');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (28, 18, 'subaru');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (29, 19, 'toyota');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (30, 20, 'triumph');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (31, 2, 'volkswagen');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (32, 21, 'volvo');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (33, 22, 'kia');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (34, 23, 'hyundai');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (35, 6, 'jeep');
INSERT INTO "model_list" ("ModelId", "Maker", "Model") VALUES (36, 19, 'scion');
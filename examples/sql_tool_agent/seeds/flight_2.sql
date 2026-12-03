PRAGMA foreign_keys=OFF;
CREATE TABLE 'airlines' (
	uid INTEGER PRIMARY KEY, 
	Airline TEXT, 
	Abbreviation TEXT, 
	Country TEXT
);
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (1, 'United Airlines', 'UAL', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (2, 'US Airways', 'USAir', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (3, 'Delta Airlines', 'Delta', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (4, 'Southwest Airlines', 'Southwest', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (5, 'American Airlines', 'American', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (6, 'Northwest Airlines', 'Northwest', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (7, 'Continental Airlines', 'Continental', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (8, 'JetBlue Airways', 'JetBlue', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (9, 'Frontier Airlines', 'Frontier', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (10, 'AirTran Airways', 'AirTran', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (11, 'Allegiant Air', 'Allegiant', 'USA');
INSERT INTO "airlines" ("uid", "Airline", "Abbreviation", "Country") VALUES (12, 'Virgin America', 'Virgin', 'USA');
CREATE TABLE 'airports' (
	City TEXT, 
	AirportCode TEXT PRIMARY KEY, 
	AirportName TEXT, 
	Country TEXT, 
	CountryAbbrev TEXT
);
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Aberdeen ', 'APG', 'Phillips AAF ', 'United States ', 'US ');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Aberdeen ', 'ABR', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Abilene ', 'DYS', 'Dyess AFB ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Abilene ', 'ABI', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Abingdon ', 'VJI', 'Virginia Highlands ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Ada ', 'ADT', 'Ada ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Adak Island ', 'ADK', 'Adak Island Ns ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Adrian ', 'ADG', 'Lenawee County ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Afton ', 'AFO', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Aiken ', 'AIK', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Ainsworth ', 'ANW', 'Ainsworth ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akhiok ', 'AKK', 'Akhiok SPB ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akiachak ', 'KKI', 'Spb ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akiak ', 'AKI', 'Akiak ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akron CO  ', 'AKO', 'Colorado Plains Regional Airport ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akron/Canton OH  ', 'CAK', 'Akron/canton Regional ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akron/Canton ', 'AKC', 'Fulton International ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Akutan ', 'KQA', 'Akutan ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alakanuk ', 'AUK', 'Alakanuk ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alameda ', 'NGZ', 'NAS ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alamogordo ', 'HMN', 'Holloman AFB ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alamogordo ', 'ALM', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alamosa ', 'ALS', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Albany ', 'NAB', 'Albany NAS ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Albany ', 'ABY', 'Dougherty County ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Albany ', 'ALB', 'Albany International ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Albany ', 'CVO', 'Albany ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Albert Lea ', 'AEL', 'Albert Lea ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Albuquerque ', 'ABQ', 'Albuquerque International ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Aleknagik ', 'WKK', 'Aleknagik ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Aleneva ', 'AED', 'Aleneva ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES (' Alexander City AL  ', 'ALX', 'Thomas C Russell Fld ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES (' Alexandria LA  ', 'AEX', 'Alexandria International ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alexandria ', 'ESF', 'Esler Field ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alexandria ', 'AXN', 'Alexandria ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alexandria Bay ', 'AXB', 'Alexandria Bay ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Algona ', 'AXG', 'Algona ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alice ', 'ALI', 'International ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES (' Aliceville AL  ', 'AIV', 'George Downer ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alitak ', 'ALZ', 'Alitak SPB ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Allakaket ', 'AET', 'Allakaket ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alliance ', 'AIA', 'Alliance ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alma ', 'AMN', 'Gratiot Community ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alpena ', 'APN', 'Alpena County Regional ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alpine ', 'ALE', 'Alpine ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alton ', 'ALN', 'Alton ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Altus ', 'LTS', 'Altus AFB ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Altus ', 'AXS', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Alyeska ', 'AQY', 'Alyeska ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES (' Amarillo   ', 'AMA', 'Rick Husband Amarillo International ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Amarillo ', 'TDW', 'Tradewind ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Ambler ', 'ABL', 'Ambler ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Amchitka ', 'AHT', 'Amchitka ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Amery ', 'AHH', 'Municipal ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Ames ', 'AMW', 'Ames ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Amityville ', 'AYZ', 'Zahns ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Amook ', 'AOS', 'Amook ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anacortes ', 'OTS', 'Anacortes ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anacostia ', 'NDV', 'USN Heliport ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anaheim ', 'ANA', 'Orange County Steel Salvage Heliport ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anaktuvuk ', 'AKP', 'Anaktuvuk ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anchorage ', 'EDF', 'Elmendorf Afb ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anchorage ', 'ANC', 'Ted Stevens Anchorage International Airport ', 'United States ', 'US');
INSERT INTO "airports" ("City", "AirportCode", "AirportName", "Country", "CountryAbbrev") VALUES ('Anchorage ', 'MRI', 'Merrill Field ', 'United States ', 'US');
CREATE TABLE 'flights' (
	Airline INTEGER, 
	FlightNo INTEGER, 
	SourceAirport TEXT, 
	DestAirport TEXT, 
	PRIMARY KEY(Airline, FlightNo),
	FOREIGN KEY (SourceAirport) REFERENCES airports(AirportCode),
	FOREIGN KEY (DestAirport) REFERENCES airports(AirportCode)
);
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 28, ' APG', ' ASY');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 29, ' ASY', ' APG');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 44, ' CVO', ' ACV');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 45, ' ACV', ' CVO');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 54, ' AHD', ' AHT');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 55, ' AHT', ' AHD');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 90, ' ATO', ' ABR');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 91, ' ABR', ' ATO');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 108, ' ANV', ' MMI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 109, ' MMI', ' ANV');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 142, ' ALI', ' AKC');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 143, ' AKC', ' ALI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 148, ' HMN', ' ABL');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 149, ' ABL', ' HMN');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 198, ' NGZ', ' AAF');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 199, ' AAF', ' NGZ');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 226, ' CVO', ' KKI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 227, ' KKI', ' CVO');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 276, ' ARB', ' ANV');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 277, ' ANV', ' ARB');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 308, ' ATE', ' AKC');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 309, ' AKC', ' ATE');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 326, ' ALX', ' ALI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 327, ' ALI', ' ALX');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 370, ' AKC', ' WKK');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 371, ' WKK', ' AKC');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 414, ' AAF', ' ALB');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 415, ' ALB', ' AAF');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 424, ' ADG', ' AOS');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 425, ' AOS', ' ADG');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 470, ' ABQ', ' MMI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 471, ' MMI', ' ABQ');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 520, ' AIV', ' ALS');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 521, ' ALS', ' AIV');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 556, ' AYZ', ' AHD');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 557, ' AHD', ' AYZ');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 560, ' AHF', ' ATO');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 561, ' ATO', ' AHF');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 604, ' ADG', ' ANN');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 605, ' ANN', ' ADG');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 608, ' AST', ' DYS');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 609, ' DYS', ' AST');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 626, ' AKI', ' AEL');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 627, ' AEL', ' AKI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 658, ' ARC', ' ALM');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 659, ' ALM', ' ARC');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 708, ' AXB', ' AFO');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 709, ' AFO', ' AXB');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 744, ' AED', ' OTS');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 745, ' OTS', ' AED');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 754, ' CVO', ' ANY');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 755, ' ANY', ' CVO');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 786, ' ACV', ' AHD');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 787, ' AHD', ' ACV');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 810, ' ARC', ' AQY');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 811, ' AQY', ' ARC');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 828, ' HMN', ' EDF');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 829, ' EDF', ' HMN');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 878, ' KKI', ' ALM');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 879, ' ALM', ' KKI');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 888, ' ALZ', ' ANW');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 889, ' ANW', ' ALZ');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 900, ' AHT', ' AXX');
INSERT INTO "flights" ("Airline", "FlightNo", "SourceAirport", "DestAirport") VALUES (1, 901, ' AXX', ' AHT');
PRAGMA foreign_keys=OFF;
CREATE TABLE "appellations" ( 
	"No" INTEGER PRIMARY KEY, 
	"Appelation" TEXT UNIQUE, 
	"County" TEXT, 
	"State" TEXT, 
	"Area" TEXT, 
	"isAVA" TEXT
);
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (1, 'Alexander Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (2, 'Amador County', 'Amador', 'California', 'Sierra Foothills', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (3, 'Amador-Mendocino-Sonoma Counties', 'N/A', 'California', 'N/A', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (4, 'Anderson Valley', 'Mendocino', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (5, 'Arroyo Grande Valley', 'San Luis Obispo', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (6, 'Atlas Peak', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (7, 'Bennett Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (8, 'Calaveras County', 'Calaveras', 'California', 'Sierra Foothills', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (9, 'California', 'N/A', 'California', 'California', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (10, 'Carneros', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (11, 'Central Coast', 'N/A', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (12, 'Chalk Hill', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (13, 'Chalone', 'Monterey', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (14, 'Contra Costa County', 'Contra Costa', 'California', 'Santa Cruz Mountains', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (15, 'Dry Creek Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (16, 'Edna Valley', 'San Luis Obispo', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (17, 'Fiddletown', 'Amador', 'California', 'Sierra Foothills', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (18, 'Green Valley of Russian River Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (19, 'Guenoc Valley', 'Lake', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (20, 'Happy Canyon of Santa Barbara', 'Santa Barbara', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (21, 'Howell Mountain', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (22, 'Knights Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (23, 'Lake County', 'Lake', 'California', 'North Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (24, 'Livermore Valley', 'Alameda', 'California', 'Santa Cruz Mountains', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (25, 'Lodi', 'San Joaquin', 'California', 'Central Valley', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (26, 'Mendocino County', 'Mendocino', 'California', 'North Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (27, 'Monterey County', 'Monterey', 'California', 'Central Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (28, 'Mount Harlan', 'San Benito', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (29, 'Mount Vedeer', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (30, 'Napa Valley', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (31, 'Napa-Sonoma counties', 'N/A', 'California', 'North Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (32, 'North Coast', 'N/A', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (33, 'Oakville', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (34, 'Paso Robles', 'San Luis Obispo', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (35, 'Red Hills Lake County', 'Lake', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (36, 'Rockpile', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (37, 'Russian River Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (38, 'Rutherford', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (39, 'San Luis Obispo County', 'San Luis Obispo', 'California', 'Central Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (40, 'Santa Barbara County', 'Santa Barbara', 'California', 'Central Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (41, 'Santa Cruz Mountains', 'N/A', 'California', 'Santa Cruz Mountains', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (42, 'Santa Lucia Highlands', 'Monterey', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (43, 'Santa Maria Valley', 'Santa Barbara', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (44, 'Santa Ynez Valley', 'Santa Barbara', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (45, 'Shenandoah Valley', 'Amador', 'California', 'Sierra Foothills', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (46, 'Sierra Foothills', 'N/A', 'California', 'Sierra Foothills', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (47, 'Solano County', 'Solano', 'California', 'North Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (48, 'Sonoma Coast', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (49, 'Sonoma County', 'Sonoma', 'California', 'North Coast', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (50, 'Sonoma Valley', 'Sonoma', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (51, 'Sonoma-Lake Counties', 'N/A', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (52, 'Spring Mountain District', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (53, 'St. Helena', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (54, 'Sta. Rita Hills', 'Santa Barbara', 'California', 'Central Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (55, 'Stags Leap District', 'Napa', 'California', 'North Coast', 'Yes');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (56, 'Yolo County', 'Yolo', 'California', 'Central Valley', 'No');
INSERT INTO "appellations" ("No", "Appelation", "County", "State", "Area", "isAVA") VALUES (57, 'Yountville', 'Napa', 'California', 'North Coast', 'Yes');
CREATE TABLE "grapes" ( 
	"ID" INTEGER PRIMARY KEY, 
	"Grape" TEXT UNIQUE, 
	"Color" TEXT 
);
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (1, 'Barbera', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (2, 'Cabernet Franc', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (3, 'Cabernet Sauvingnon', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (4, 'Chardonnay', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (5, 'Grenache', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (6, 'Malbec', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (7, 'Marsanne', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (8, 'Merlot', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (9, 'Mourvedre', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (10, 'Muscat', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (11, 'Petite Sirah', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (12, 'Pinot Noir', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (13, 'Riesling', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (14, 'Roussanne', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (15, 'Sangiovese', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (16, 'Sauvignon Blanc', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (17, 'Syrah', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (18, 'Tempranillo', 'Red');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (19, 'Viognier', 'White');
INSERT INTO "grapes" ("ID", "Grape", "Color") VALUES (20, 'Zinfandel', 'Red');
CREATE TABLE "wine" ( 
	"No" INTEGER, 
	"Grape" TEXT, 
	"Winery" TEXT, 
	"Appelation" TEXT, 
	"State" TEXT, 
	"Name" TEXT, 
	"Year" INTEGER, 
	"Price" INTEGER, 
	"Score" INTEGER, 
	"Cases" INTEGER, 
	"Drink" TEXT,
	FOREIGN KEY (Grape) REFERENCES grapes(Grape),
	FOREIGN KEY (Appelation) REFERENCES appellations(Appelation)
);
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (1, 'Zinfandel', 'Robert Biale', 'St. Helena', 'California', 'Old Kraft Vineyard', 2008, 44, 93, 275, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (2, 'Zinfandel', 'Chiarello Family', 'Napa Valley', 'California', 'Giana', 2008, 35, 93, 480, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (3, 'Zinfandel', 'Robert Biale', 'Napa Valley', 'California', 'Black Chicken', 2008, 40, 91, 2700, '2012');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (4, 'Zinfandel', 'Robert Biale', 'Napa Valley', 'California', 'Napa Ranches', 2008, 38, 89, 525, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (5, 'Zinfandel', 'Robert Biale', 'St. Helena', 'California', 'Varozza Vineyard', 2008, 44, 88, 275, '2012');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (6, 'Zinfandel', 'Pedroncelli', 'Dry Creek Valley', 'California', 'Mother Clone', 2008, 15, 88, 6000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (7, 'Zinfandel', 'Rutherford Ranch', 'Napa Valley', 'California', 'Zinfandel', 2007, 18, 87, 1552, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (8, 'Sauvignon Blanc', 'Altamura', 'Napa Valley', 'California', 'Sauvignon Blanc', 2007, 48, 92, 500, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (9, 'Sauvignon Blanc', 'Capture', 'Sonoma County', 'California', 'Les Pionniers', 2009, 36, 92, 360, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (10, 'Sauvignon Blanc', 'Brander', 'Santa Ynez Valley', 'California', 'Cuvee Nicolas', 2009, 25, 91, 377, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (11, 'Sauvignon Blanc', 'Capture', 'California', 'California', 'Tradition', 2009, 30, 91, 875, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (12, 'Sauvignon Blanc', 'John Anthony', 'Carneros', 'California', 'Church Vineyard', 2009, 28, 91, 354, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (13, 'Sauvignon Blanc', 'Peter Michael', 'Knights Valley', 'California', 'LApres-Midi', 2008, 48, 91, 1260, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (14, 'Sauvignon Blanc', 'Grey Stack', 'Bennett Valley', 'California', 'Rosemarys Block Dry Stack Vineyard', 2009, 28, 90, 700, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (15, 'Sauvignon Blanc', 'Round Pond Estate', 'Rutherford', 'California', 'Sauvignon Blanc', 2009, 26, 90, 714, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (16, 'Sauvignon Blanc', 'Beckmen', 'Santa Ynez Valley', 'California', 'Sauvignon Blanc', 2009, 16, 89, 1500, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (17, 'Sauvignon Blanc', 'Beltane Ranch', 'Sonoma Valley', 'California', 'Sauvignon Blanc', 2009, 23, 89, 413, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (18, 'Sauvignon Blanc', 'Brander', 'Santa Ynez Valley', 'California', 'Mesa Verde Vineyard', 2009, 22, 89, 380, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (19, 'Sauvignon Blanc', 'Cade', 'Napa Valley', 'California', 'Sauvignon Blanc', 2008, 26, 89, 5200, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (20, 'Sauvignon Blanc', 'Jericho Canyon', 'Napa Valley', 'California', 'Sauvignon Blanc', 2009, 25, 89, 370, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (21, 'Sauvignon Blanc', 'John Anthony', 'Napa Valley', 'California', 'Sauvignon Blanc', 2009, 19, 89, 3098, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (22, 'Sauvignon Blanc', 'Kenzo', 'Napa Valley', 'California', 'Asatsuyu', 2008, 60, 89, 600, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (23, 'Sauvignon Blanc', 'Madrigal', 'Napa Valley', 'California', 'Estate', 2009, 25, 89, 200, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (24, 'Sauvignon Blanc', 'Joseph Phelps', 'St. Helena', 'California', 'Sauvignon Blanc', 2008, 32, 89, 2000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (25, 'Sauvignon Blanc', 'Sbragia Family', 'Dry Creek Valley', 'California', 'Home Ranch', 2009, 20, 89, 1698, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (26, 'Sauvignon Blanc', 'Selene', 'Carneros', 'California', 'Hyde Vineyards', 2009, 27, 89, 750, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (27, 'Sauvignon Blanc', 'Brander', 'Santa Ynez Valley', 'California', 'Purisma Mountain', 2009, 25, 88, 260, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (28, 'Sauvignon Blanc', 'Cimarone', 'Happy Canyon of Santa Barbara', 'California', '3CV Grassini Family Vineyards', 2009, 21, 88, 270, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (29, 'Sauvignon Blanc', 'Sbragia Family', 'Dry Creek Valley', 'California', 'Schmidt Ranch', 2009, 24, 88, 602, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (30, 'Sauvignon Blanc', 'Azur', 'Rutherford', 'California', 'Sauvignon Blanc', 2009, 24, 87, 1000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (31, 'Sauvignon Blanc', 'Brander', 'Santa Ynez Valley', 'California', 'Cuvee Natalie', 2009, 18, 87, 857, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (32, 'Sauvignon Blanc', 'Brander', 'Santa Ynez Valley', 'California', 'au Naturel', 2009, 32, 87, 759, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (33, 'Sauvignon Blanc', 'Handley', 'Dry Creek Valley', 'California', 'Handley Vineyard', 2008, 15, 87, 1214, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (34, 'Sauvignon Blanc', 'Imagery', 'Sonoma Valley', 'California', 'Wow Oui', 2009, 27, 87, 874, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (35, 'Sauvignon Blanc', 'Koehler', 'Santa Ynez Valley', 'California', 'Sauvignon Blanc', 2008, 12, 87, 505, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (36, 'Sauvignon Blanc', 'Pomelo', 'California', 'California', 'Sauvignon Blanc', 2009, 10, 87, 50000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (37, 'Sauvignon Blanc', 'Twomey', 'Napa Valley', 'California', 'Sauvignon Blanc', 2009, 25, 87, 3326, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (38, 'Sauvignon Blanc', 'White Oak', 'Russian River Valley', 'California', 'Sauvignon Blanc', 2008, 16, 87, 2000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (39, 'Sauvignon Blanc', 'Benziger', 'Sonoma-Lake Counties', 'California', 'Sauvignon Blanc', 2009, 15, 86, 20000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (40, 'Sauvignon Blanc', 'Kunde Estate', 'Sonoma Valley', 'California', 'Magnolia Lane', 2009, 16, 86, 15000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (41, 'Sauvignon Blanc', 'J. Lohr', 'Napa Valley', 'California', 'Carols Vineyard', 2009, 24, 86, 2900, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (42, 'Sauvignon Blanc', 'Pedroncelli', 'Dry Creek Valley', 'California', 'East Side Vineyards', 2009, 12, 86, 5100, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (43, 'Sauvignon Blanc', 'Star Lane', 'Santa Ynez Valley', 'California', 'Sauvignon Blanc', 2008, 20, 86, 2800, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (44, 'Sauvignon Blanc', 'Angeline', 'Russian River Valley', 'California', 'Sauvignon Blanc', 2009, 14, 85, 8500, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (45, 'Sauvignon Blanc', 'Manifesto!', 'North Coast', 'California', 'Sauvignon Blanc', 2008, 12, 85, 8100, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (46, 'Sauvignon Blanc', 'Mirassou', 'California', 'California', 'Sauvignon Blanc', 2008, 12, 85, 42000, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (47, 'Sauvignon Blanc', 'No', 'Lake County', 'California', 'Sauvignon Blanc', 2008, 12, 85, 4210, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (48, 'Cabernet Sauvingnon', 'Chappellet', 'Napa Valley', 'California', 'Pritchard Hill', 2007, 135, 96, 3368, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (49, 'Cabernet Sauvingnon', 'Lewis', 'Napa Valley', 'California', 'Reserve', 2007, 130, 95, 1700, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (50, 'Cabernet Sauvingnon', 'Neyers', 'Napa Valley', 'California', 'Neyers Ranch - Conn Valley', 2007, 48, 95, 575, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (51, 'Cabernet Sauvingnon', 'Ramey', 'Napa Valley', 'California', 'Annum', 2007, 85, 95, 1700, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (52, 'Cabernet Sauvingnon', 'Round Pond Estate', 'Rutherford', 'California', 'Cabernet Sauvignon', 2007, 50, 94, 4018, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (53, 'Cabernet Sauvingnon', 'Carter', 'Napa Valley', 'California', 'Beckstoffer To Kalon Vineyard', 2007, 125, 92, 190, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (54, 'Cabernet Sauvingnon', 'Carter', 'Napa Valley', 'California', 'Coliseum Block', 2007, 125, 92, 277, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (55, 'Cabernet Sauvingnon', 'Ehlers Estate', 'St. Helena', 'California', '1886', 2007, 95, 92, 800, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (56, 'Cabernet Sauvingnon', 'Fontanella Family', 'Mount Vedeer', 'California', 'Cabernet Sauvignon', 2007, 50, 92, 650, '2010');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (57, 'Cabernet Sauvingnon', 'Janzen', 'Napa Valley', 'California', 'Beckstoffer To Kalon Vineyard', 2007, 135, 92, 235, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (58, 'Cabernet Sauvingnon', 'Morlet', 'Napa Valley', 'California', 'Couer de Valee', 2007, 175, 92, 250, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (59, 'Cabernet Sauvingnon', 'Penche', 'Napa Valley', 'California', 'Cabernet Sauvignon', 2006, 60, 92, 354, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (60, 'Pinot Noir', 'Kosta Browne', 'Russian River Valley', 'California', 'Amber Ridge Vineyard', 2008, 72, 95, 600, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (61, 'Pinot Noir', 'Kosta Browne', 'Russian River Valley', 'California', 'Keefer Ranch', 2008, 72, 95, 613, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (62, 'Pinot Noir', 'Kosta Browne', 'Russian River Valley', 'California', 'Koplen Vineyard', 2008, 72, 95, 792, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (63, 'Pinot Noir', 'Patz & Hall', 'Russian River Valley', 'California', 'Freestone Hill', 2007, 70, 95, 245, 'now');
INSERT INTO "wine" ("No", "Grape", "Winery", "Appelation", "State", "Name", "Year", "Price", "Score", "Cases", "Drink") VALUES (64, 'Pinot Noir', 'Foxen', 'Santa Maria Valley', 'California', 'Julias Vineyard', 2008, 56, 94, 670, 'now');
PRAGMA foreign_keys=OFF;
CREATE TABLE airlines (
   alid integer PRIMARY KEY,      -- Id of the airline
   name text,                     -- Name of the airline
   iata varchar(2),               -- 2-letter IATA code. empty or null if not assigned/unknown 
   icao varchar(3),               -- 3-letter ICAO code. empty or null if not assigned
   callsign text,                 -- Airline callsign
   country text,                  -- Country or territory where airline is incorporated
   active varchar(2)              -- "Y" if the airline is or has until recently been operational,
);
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (-1, 'Unknown', '-', 'N/A', NULL, NULL, 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (1, 'Private flight', '-', 'N/A', '', '', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (2, '135 Airways', '', 'GNL', 'GENERAL', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (3, '1Time Airline', '1T', 'RNX', 'NEXTIME', 'South Africa', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (4, '2 Sqn No 1 Elementary Flying Training School', '', 'WYT', '', 'United Kingdom', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (5, '213 Flight Unit', '', 'TFU', '', 'Russia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (6, '223 Flight Unit State Airline', '', 'CHD', 'CHKALOVSK-AVIA', 'Russia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (7, '224th Flight Unit', '', 'TTF', 'CARGO UNIT', 'Russia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (8, '247 Jet Ltd', '', 'TWF', 'CLOUD RUNNER', 'United Kingdom', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (9, '3D Aviation', '', 'SEC', 'SECUREX', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (10, '40-Mile Air', 'Q5', 'MLA', 'MILE-AIR', 'United States', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (11, '4D Air', '', 'QRT', 'QUARTET', 'Thailand', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (12, '611897 Alberta Limited', '', 'THD', 'DONUT', 'Canada', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (13, 'Ansett Australia', 'AN', 'AAA', 'ANSETT', 'Australia', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (14, 'Abacus International', '1B', '', '', 'Singapore', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (15, 'Abelag Aviation', 'W9', 'AAB', 'ABG', 'Belgium', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (16, 'Army Air Corps', '', 'AAC', 'ARMYAIR', 'United Kingdom', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (17, 'Aero Aviation Centre Ltd.', '', 'AAD', 'SUNRISE', 'Canada', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (18, 'Aero Servicios Ejecutivos Internacionales', '', 'SII', 'ASEISA', 'Mexico', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (19, 'Aero Biniza', '', 'BZS', 'BINIZA', 'Mexico', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (20, 'Aero Albatros', '', 'ABM', 'ALBATROS ESPANA', 'Spain', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (21, 'Aigle Azur', 'ZI', 'AAF', 'AIGLE AZUR', 'France', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (22, 'Aloha Airlines', 'AQ', 'AAH', 'ALOHA', 'United States', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (23, 'Alaska Island Air', '', 'AAK', 'ALASKA ISLAND', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (24, 'American Airlines', 'AA', 'AAL', 'AMERICAN', 'United States', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (25, 'Aviation Management Corporation', '', 'AAM', 'AM CORP', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (26, 'Atlantis Airlines (USA)', '', 'AAO', 'ATLANTIS AIR', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (27, 'Aerovista Airlines', '', 'AAP', 'AEROVISTA GROUP', 'United Arab Emirates', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (28, 'Asiana Airlines', 'OZ', 'AAR', 'ASIANA', 'Republic of Korea', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (29, 'Askari Aviation', '4K', 'AAS', 'AL-AAS', 'Pakistan', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (30, 'Australia Asia Airlines', '', 'AAU', 'AUSTASIA', 'Australia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (31, 'Astro Air International', '', 'AAV', 'ASTRO-PHIL', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (32, 'Afriqiyah Airways', '8U', 'AAW', 'AFRIQIYAH', 'Libya', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (33, 'Afrinat International Airlines', 'Q9', 'AFU', '', 'Gambia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (34, "Afric'air Express", '', 'AAX', 'AFREX', 'Ivory Coast', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (35, 'Allegiant Air', 'G4', 'AAY', 'ALLEGIANT', 'United States', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (36, 'Angus Aviation', '', 'AAZ', 'ANGUS', 'Canada', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (37, 'Artem-Avia', '', 'ABA', 'ARTEM-AVIA', 'Ukraine', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (38, 'African Business and Transportations', '', 'ABB', 'AFRICAN BUSINESS-', 'Democratic Republic of the Congo', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (39, 'Aban Air', 'K5', 'ABE', 'ABAN', 'Iran', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (40, 'Aerial Oy', '', 'ABF', 'SKYWINGS', 'Finland', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (41, 'Abakan-Avia', '', 'ABG', 'ABAKAN-AVIA', 'Russia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (42, 'ABSA - Aerolinhas Brasileiras', 'M3', 'TUS', 'ABSA Cargo', 'Brazil', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (43, 'Abaet', '', 'ABJ', 'Abaet', 'Brazil', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (44, 'Alberta Citylink', '', 'ABK', 'ALBERTA CITYLINK', 'Canada', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (45, 'APSA Colombia', '', 'ABO', 'AEROEXPRESO', 'Colombia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (46, 'Aerovias Bueno', '', 'ABU', 'AEROBUENO', 'Colombia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (47, 'Aerocenter', '', 'ACR', ' Escuela de Formacion de Pioltos Privados de Avion', 'AEROCENTER', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (48, 'Antrak Air', '04', 'ABV', 'ANTRAK', 'Ghana', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (49, 'Airborne Express', 'GB', 'ABX', 'ABEX', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (50, 'ABX Air', 'GB', 'ABX', 'ABEX', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (51, 'ATA Brasil', '', 'ABZ', 'ATA-BRAZIL', 'Brazil', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (52, 'Avcard Services', '', 'ACC', '', 'United Kingdom', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (53, 'Academy Airlines', '', 'ACD', 'ACADEMY', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (54, 'Aero Comondu', '', 'ACO', 'AERO COMONDU', 'Mexico', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (55, 'Astral Aviation', '8V', 'ACP', 'ASTRAL CARGO', 'Kenya', 'Y');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (56, 'Air Cess', '', 'ACS', '', 'Liberia', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (57, 'Air Aurora', '', 'AAI', 'BOREALIS', 'United States', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (58, 'Air Cargo Transportation System', '', 'ACU', 'AFRISPIRIT', 'Kenya', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (59, 'Air Charter Service', '', 'ACV', '', 'United Kingdom', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (60, 'Aero Asia International', 'E4', 'RSO', 'AERO ASIA', 'Pakistan', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (61, 'Air Charters', '', 'ACX', 'PARAIR', 'Canada', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (62, 'Air Togo', 'YT', 'TGA', 'AIR TOGO', 'Togo', 'N');
INSERT INTO "airlines" ("alid", "name", "iata", "icao", "callsign", "country", "active") VALUES (63, 'Air Somalia', '', 'RSM', 'AIR SOMALIA', 'Somali Republic', 'N');
CREATE TABLE airports (
   apid integer PRIMARY KEY,      -- Id of the airport
   name text NOT NULL,            -- Name of airport
   city text,                     -- Main city served by airport
   country text,                  -- Country or territory where airport is located
   x real,                        -- Latitude of airport: Decimal degrees, usually to six
                                  -- significant digits. Negative is South, positive is North
   y real,                        -- Longitude of airport: Decimal degrees, usually to six 
                                  -- significant digits. Negative is West, positive is East
   elevation bigint,              -- Altitude of airport measured in feets
   iata character varchar(3),     -- 3-letter IATA code. empty or null if not assigned/unknown
   icao character varchar(4)      -- 4-letter ICAO code. empty or null if not assigned
   
);
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (1, 'Goroka Airport', 'Goroka', 'Papua New Guinea', 145.391998291, -6.081689834590001, 5282, 'GKA', 'AYGA');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (2, 'Madang Airport', 'Madang', 'Papua New Guinea', 145.789001465, -5.20707988739, 20, 'MAG', 'AYMD');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (3, 'Mount Hagen Kagamuga Airport', 'Mount Hagen', 'Papua New Guinea', 144.29600524902344, -5.826789855957031, 5388, 'HGU', 'AYMH');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (4, 'Nadzab Airport', 'Nadzab', 'Papua New Guinea', 146.725977, -6.569803, 239, 'LAE', 'AYNZ');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (5, 'Port Moresby Jacksons International Airport', 'Port Moresby', 'Papua New Guinea', 147.22000122070312, -9.443380355834961, 146, 'POM', 'AYPY');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (6, 'Wewak International Airport', 'Wewak', 'Papua New Guinea', 143.669006348, -3.58383011818, 19, 'WWK', 'AYWK');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (7, 'Narsarsuaq Airport', 'Narssarssuaq', 'Greenland', -45.4259986877, 61.1604995728, 112, 'UAK', 'BGBW');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (8, 'Godthaab / Nuuk Airport', 'Godthaab', 'Greenland', -51.6781005859, 64.19090271, 283, 'GOH', 'BGGH');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (9, 'Kangerlussuaq Airport', 'Sondrestrom', 'Greenland', -50.7116031647, 67.0122218992, 165, 'SFJ', 'BGSF');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (10, 'Thule Air Base', 'Thule', 'Greenland', -68.7032012939, 76.5311965942, 251, 'THU', 'BGTL');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (11, 'Akureyri Airport', 'Akureyri', 'Iceland', -18.07270050048828, 65.66000366210938, 6, 'AEY', 'BIAR');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (12, 'Egilsstaðir Airport', 'Egilsstadir', 'Iceland', -14.401399612426758, 65.2833023071289, 76, 'EGS', 'BIEG');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (13, 'Hornafjörður Airport', 'Hofn', 'Iceland', -15.2272, 64.295601, 24, 'HFN', 'BIHN');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (14, 'Húsavík Airport', 'Husavik', 'Iceland', -17.426001, 65.952301, 48, 'HZK', 'BIHU');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (15, 'Ísafjörður Airport', 'Isafjordur', 'Iceland', -23.135299682617188, 66.05809783935547, 8, 'IFJ', 'BIIS');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (16, 'Keflavik International Airport', 'Keflavik', 'Iceland', -22.605600357056, 63.985000610352, 171, 'KEF', 'BIKF');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (17, 'Patreksfjörður Airport', 'Patreksfjordur', 'Iceland', -23.965, 65.555801, 11, 'PFJ', 'BIPA');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (18, 'Reykjavik Airport', 'Reykjavik', 'Iceland', -21.9405994415, 64.1299972534, 48, 'RKV', 'BIRK');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (19, 'Siglufjörður Airport', 'Siglufjordur', 'Iceland', -18.9167, 66.133301, 10, 'SIJ', 'BISI');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (20, 'Vestmannaeyjar Airport', 'Vestmannaeyjar', 'Iceland', -20.278900146484375, 63.42430114746094, 326, 'VEY', 'BIVM');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (21, 'Sault Ste Marie Airport', 'Sault Sainte Marie', 'Canada', -84.5093994140625, 46.48500061035156, 630, 'YAM', 'CYAM');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (22, 'Winnipeg / St. Andrews Airport', 'Winnipeg', 'Canada', -97.03250122070001, 50.0564002991, 760, 'YAV', 'CYAV');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (23, 'Halifax / CFB Shearwater Heliport', 'Halifax', 'Canada', -63.499401092499994, 44.6397018433, 144, 'YAW', 'CYAW');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (24, 'St. Anthony Airport', 'St. Anthony', 'Canada', -56.083099365200006, 51.3918991089, 108, 'YAY', 'CYAY');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (25, 'Tofino / Long Beach Airport', 'Tofino', 'Canada', -125.775583, 49.079833, 80, 'YAZ', 'CYAZ');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (26, 'Kugaaruk Airport', 'Pelly Bay', 'Canada', -89.808098, 68.534401, 56, 'YBB', 'CYBB');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (27, 'Baie Comeau Airport', 'Baie Comeau', 'Canada', -68.20439910888672, 49.13249969482422, 71, 'YBC', 'CYBC');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (28, 'CFB Bagotville', 'Bagotville', 'Canada', -70.99639892578125, 48.33060073852539, 522, 'YBG', 'CYBG');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (29, 'Baker Lake Airport', 'Baker Lake', 'Canada', -96.077796936, 64.29889678960001, 59, 'YBK', 'CYBK');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (30, 'Campbell River Airport', 'Campbell River', 'Canada', -125.27100372314453, 49.950801849365234, 346, 'YBL', 'CYBL');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (31, 'Brandon Municipal Airport', 'Brandon', 'Canada', -99.951897, 49.91, 1343, 'YBR', 'CYBR');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (32, 'Cambridge Bay Airport', 'Cambridge Bay', 'Canada', -105.138000488, 69.1081008911, 90, 'YCB', 'CYCB');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (33, 'Nanaimo Airport', 'Nanaimo', 'Canada', -123.869862556, 49.054970224899996, 92, 'YCD', 'CYCD');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (34, 'Castlegar/West Kootenay Regional Airport', 'Castlegar', 'Canada', -117.632003784, 49.2963981628, 1624, 'YCG', 'CYCG');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (35, 'Miramichi Airport', 'Chatham', 'Canada', -65.449203, 47.007801, 108, 'YCH', 'CYCH');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (36, 'Charlo Airport', 'Charlo', 'Canada', -66.330299, 47.990799, 132, 'YCL', 'CYCL');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (37, 'Kugluktuk Airport', 'Coppermine', 'Canada', -115.143997192, 67.81670379639999, 74, 'YCO', 'CYCO');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (38, 'Coronation Airport', 'Coronation', 'Canada', -111.444999695, 52.0750007629, 2595, 'YCT', 'CYCT');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (39, 'Chilliwack Airport', 'Chilliwack', 'Canada', -121.939002991, 49.1528015137, 32, 'YCW', 'CYCW');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (40, 'Clyde River Airport', 'Clyde River', 'Canada', -68.5167007446, 70.4860992432, 87, 'YCY', 'CYCY');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (41, 'Coral Harbour Airport', 'Coral Harbour', 'Canada', -83.3593978882, 64.1932983398, 210, 'YZS', 'CYZS');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (42, 'Dawson City Airport', 'Dawson', 'Canada', -139.1280059814453, 64.04309844970703, 1215, 'YDA', 'CYDA');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (43, 'Burwash Airport', 'Burwash', 'Canada', -139.04100036621094, 61.37110137939453, 2647, 'YDB', 'CYDB');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (44, 'Princeton Airport', 'Princeton', 'Canada', -120.511001587, 49.4681015015, 2298, 'YDC', 'CYDC');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (45, 'Deer Lake Airport', 'Deer Lake', 'Canada', -57.39139938354492, 49.21080017089844, 72, 'YDF', 'CYDF');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (46, 'Dease Lake Airport', 'Dease Lake', 'Canada', -130.031997681, 58.4221992493, 2600, 'YDL', 'CYDL');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (47, 'Dauphin Barker Airport', 'Dauphin', 'Canada', -100.052001953125, 51.100799560546875, 999, 'YDN', 'CYDN');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (48, 'Dawson Creek Airport', 'Dawson Creek', 'Canada', -120.18299865722656, 55.7422981262207, 2148, 'YDQ', 'CYDQ');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (49, 'Edmonton International Airport', 'Edmonton', 'Canada', -113.580001831, 53.309700012200004, 2373, 'YEG', 'CYEG');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (50, 'Arviat Airport', 'Eskimo Point', 'Canada', -94.07080078119999, 61.0942001343, 32, 'YEK', 'CYEK');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (51, 'Estevan Airport', 'Estevan', 'Canada', -102.966003418, 49.2103004456, 1905, 'YEN', 'CYEN');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (52, 'Edson Airport', 'Edson', 'Canada', -116.464996338, 53.578899383499994, 3043, 'YET', 'CYET');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (53, 'Eureka Airport', 'Eureka', 'Canada', -85.814201355, 79.9946975708, 256, 'YEU', 'CYEU');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (54, 'Inuvik Mike Zubko Airport', 'Inuvik', 'Canada', -133.483001709, 68.30419921880001, 224, 'YEV', 'CYEV');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (55, 'Iqaluit Airport', 'Iqaluit', 'Canada', -68.5558013916, 63.756401062, 110, 'YFB', 'CYFB');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (56, 'Fredericton Airport', 'Fredericton', 'Canada', -66.53720092773438, 45.868900299072266, 68, 'YFC', 'CYFC');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (57, 'Forestville Airport', 'Forestville', 'Canada', -69.09719848632812, 48.74610137939453, 293, 'NULL', 'CYFE');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (58, 'Flin Flon Airport', 'Flin Flon', 'Canada', -101.68199920654297, 54.6781005859375, 997, 'YFO', 'CYFO');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (59, 'Fort Resolution Airport', 'Fort Resolution', 'Canada', -113.690002441, 61.1808013916, 526, 'YFR', 'CYFR');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (60, 'Fort Simpson Airport', 'Fort Simpson', 'Canada', -121.23699951171875, 61.76020050048828, 555, 'YFS', 'CYFS');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (61, 'Kingston Norman Rogers Airport', 'Kingston', 'Canada', -76.5969009399414, 44.22529983520508, 305, 'YGK', 'CYGK');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (62, 'La Grande Rivière Airport', 'La Grande Riviere', 'Canada', -77.7042007446289, 53.625301361083984, 639, 'YGL', 'CYGL');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (63, 'Gaspé (Michel-Pouliot) Airport', 'Gaspe', 'Canada', -64.4785995483, 48.7752990723, 112, 'YGP', 'CYGP');
INSERT INTO "airports" ("apid", "name", "city", "country", "x", "y", "elevation", "iata", "icao") VALUES (64, 'Geraldton Greenstone Regional Airport', 'Geraldton', 'Canada', -86.93939971923828, 49.77830123901367, 1144, 'YGQ', 'CYGQ');
CREATE TABLE routes (
   rid integer PRIMARY KEY,
   dst_apid integer,              -- Id of destination airport
   dst_ap varchar(4),             -- 3-letter (IATA) or 4-letter (ICAO) code of the destination airport
   src_apid bigint,               -- Id of source airport
   src_ap varchar(4),             -- 3-letter (IATA) or 4-letter (ICAO) code of the source airport
   alid bigint,                   -- Id of airline
   airline varchar(4),            -- 2-letter (IATA) or 3-letter (ICAO) code of the airline
   codeshare text,                -- "Y" if this flight is a codeshare (that is, not operated by 
                                  -- Airline, but another carrier), empty otherwise
   FOREIGN KEY(dst_apid) REFERENCES airports(apid),
   FOREIGN KEY(src_apid) REFERENCES airports(apid),
   FOREIGN KEY(alid)     REFERENCES airlines(alid)
);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (37, 2990, 'KZ', 2965, 'AER', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (38, 2990, 'KZ', 2966, 'ASF', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (39, 2962, 'MRV', 2966, 'ASF', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (40, 2990, 'KZ', 2968, 'CEK', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (41, 4078, 'OVB', 2968, 'CEK', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (42, 2990, 'KZ', 4029, 'DME', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (43, 6969, 'BC', 4029, 'DME', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (45, 6160, 'A', 4029, 'DME', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (46, 2952, 'KGD', 6156, 'EGO', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (47, 2990, 'KZ', 6156, 'EGO', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (48, 6969, 'BC', 2922, 'GYD', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (49, 6156, 'EGO', 2952, 'KGD', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (50, 2965, 'AER', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (51, 2966, 'ASF', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (52, 2968, 'CEK', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (53, 4029, 'DME', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (54, 6156, 'EGO', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (55, 2948, 'ED', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (56, 2975, 'SVX', 2990, 'KZ', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (57, 2990, 'KZ', 2948, 'ED', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (58, 6969, 'BC', 2948, 'ED', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (59, 6160, 'A', 2948, 'ED', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (60, 2966, 'ASF', 2962, 'MRV', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (61, 4029, 'DME', 6969, 'BC', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (62, 2922, 'GYD', 6969, 'BC', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (63, 2948, 'ED', 6969, 'BC', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (64, 2975, 'SVX', 6969, 'BC', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (65, 2975, 'SVX', 2972, 'JC', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (66, 6160, 'A', 2972, 'JC', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (67, 2975, 'SVX', 4364, 'X', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (68, 2968, 'CEK', 4078, 'OVB', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (69, 2975, 'SVX', 4078, 'OVB', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (70, 2990, 'KZ', 2975, 'SVX', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (71, 6969, 'BC', 2975, 'SVX', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (72, 2972, 'JC', 2975, 'SVX', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (73, 4364, 'X', 2975, 'SVX', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (74, 4078, 'OVB', 2975, 'SVX', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (76, 4029, 'DME', 6160, 'A', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (77, 2948, 'ED', 6160, 'A', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (78, 2972, 'JC', 6160, 'A', 410, '2B', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (79, 2937, 'IKT', 2936, 'BTK', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (80, 4078, 'OVB', 2936, 'BTK', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (81, 4078, 'OVB', 2968, 'CEK', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (82, 2937, 'IKT', 2935, 'HTA', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (83, 2936, 'BTK', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (84, 2935, 'HTA', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (86, 8944, 'ODO', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (87, 4078, 'OVB', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (88, 6924, 'KX', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (89, 9026, 'K', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (90, 2923, 'YKS', 2937, 'IKT', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (92, 4078, 'OVB', 2925, 'MJZ', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (93, 2937, 'IKT', 8944, 'ODO', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (94, 2936, 'BTK', 4078, 'OVB', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (95, 2968, 'CEK', 4078, 'OVB', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (96, 2937, 'IKT', 4078, 'OVB', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (97, 2937, 'IKT', 6924, 'KX', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (98, 2937, 'IKT', 9026, 'K', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (99, 2937, 'IKT', 2923, 'YKS', 1654, '2G', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (100, 2789, 'IM', 2786, 'AYP', 8359, '2I', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (101, 2789, 'IM', 2812, 'CZ', 8359, '2I', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (102, 2808, 'PEM', 2812, 'CZ', 8359, '2I', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (103, 2789, 'IM', 6067, 'H', 8359, '2I', NULL);
INSERT INTO "routes" ("rid", "dst_apid", "dst_ap", "src_apid", "src_ap", "alid", "airline", "codeshare") VALUES (104, 2781, 'PC', 2801, 'IQT', 8359, '2I', NULL);
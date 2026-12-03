PRAGMA foreign_keys=OFF;
CREATE TABLE "Campuses" (
	"Id" INTEGER PRIMARY KEY, 
	"Campus" TEXT, 
	"Location" TEXT, 
	"County" TEXT, 
	"Year" INTEGER 
);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (1, 'California State University-Bakersfield', 'Bakersfield', 'Kern', 1965);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (2, 'California State University-Channel Islands', 'Camarillo', 'Ventura', 2002);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (3, 'California State University-Chico', 'Chico', 'Butte', 1887);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (4, 'California State University-Dominguez Hills', 'Carson', 'Los Angeles', 1960);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (5, 'California State University-East Bay', 'Hayward', 'Alameida', 1957);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (6, 'Fresno State University', 'Fresno', 'Fresno', 1911);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (7, 'California State University-Fullerton', 'Fullerton', 'Orange', 1957);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (8, 'Humboldt State University', 'Arcata', 'Humboldt', 1913);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (9, 'Long Beach State University', 'Long Beach', 'Los Angeles', 1949);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (10, 'California State University-Los Angeles', 'Los Angeles', 'Los Angeles', 1947);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (11, 'California  Maritime Academy', 'Vallejo', 'Solano', 1929);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (12, 'California State University-Monterey Bay', 'Seaside', 'Monterey', 1994);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (13, 'California State University-Northridge', 'Northridge', 'Los Angeles', 1958);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (14, 'California State Polytechnic University-Pomona', 'Pomona', 'Los Angeles', 1938);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (15, 'California State University-Sacramento', 'Sacramento', 'Sacramento', 1947);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (16, 'California State University-San Bernardino', 'San Bernardino', 'San Bernardino', 1960);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (17, 'San Diego State University', 'San Diego', 'San Diego', 1897);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (18, 'San Francisco State University', 'San Francisco', 'San Francisco', 1899);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (19, 'San Jose State University', 'San Jose', 'Santa Clara', 1857);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (20, 'California Polytechnic State University-San Luis Obispo', 'San Luis Obispo', 'San Luis Obispo', 1901);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (21, 'California State University-San Marcos', 'San Marcos', 'San Diego', 1989);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (22, 'Sonoma State University', 'Rohnert Park', 'Sonoma', 1960);
INSERT INTO "Campuses" ("Id", "Campus", "Location", "County", "Year") VALUES (23, 'California State University-Stanislaus', 'Turlock', 'Stanislaus', 1957);
CREATE TABLE "csu_fees" ( 
	"Campus" INTEGER PRIMARY KEY, 
	"Year" INTEGER, 
	"CampusFee" INTEGER,
	FOREIGN KEY (Campus) REFERENCES Campuses(Id)
);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (1, 1996, 1951);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (2, 2003, 1868);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (3, 1996, 2042);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (4, 1996, 1816);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (5, 1996, 1818);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (6, 1996, 1916);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (7, 1996, 1797);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (8, 1996, 1884);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (9, 1996, 1824);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (10, 1996, 1751);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (11, 1996, 2258);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (12, 1996, 2009);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (13, 1996, 1970);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (14, 1996, 1903);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (15, 1996, 1950);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (16, 1996, 1875);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (17, 1996, 1902);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (18, 1996, 1978);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (19, 1996, 2001);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (20, 1996, 2204);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (21, 1996, 1720);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (22, 1996, 2110);
INSERT INTO "csu_fees" ("Campus", "Year", "CampusFee") VALUES (23, 1996, 1915);
CREATE TABLE "degrees" ( 
	"Year" INTEGER,
	"Campus" INTEGER, 
	"Degrees" INTEGER,
	PRIMARY KEY (Year, Campus),
	FOREIGN KEY (Campus) REFERENCES Campuses(Id)
);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1990, 1, 701);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1991, 1, 681);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1992, 1, 791);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1993, 1, 801);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1994, 1, 849);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1995, 1, 818);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1996, 1, 804);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1997, 1, 928);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1998, 1, 816);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1999, 1, 959);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2000, 1, 955);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2001, 1, 1086);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2002, 1, 1151);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2003, 1, 1193);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2004, 1, 1243);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2002, 2, 2);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2003, 2, 142);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2004, 2, 346);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1990, 3, 2880);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1991, 3, 3036);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1992, 3, 3026);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1993, 3, 3008);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1994, 3, 2852);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1995, 3, 2678);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1996, 3, 2636);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1997, 3, 2453);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1998, 3, 2677);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1999, 3, 2401);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2000, 3, 2696);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2001, 3, 2943);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2002, 3, 3045);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2003, 3, 3128);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2004, 3, 2724);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1990, 4, 1128);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1991, 4, 1218);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1992, 4, 1471);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1993, 4, 1598);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1994, 4, 1744);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1995, 4, 1693);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1996, 4, 1728);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1997, 4, 1735);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1998, 4, 1806);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1999, 4, 1651);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2000, 4, 1703);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2001, 4, 1746);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2002, 4, 1775);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2003, 4, 1849);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2004, 4, 1716);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1990, 5, 2025);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1991, 5, 1960);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1992, 5, 1976);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1993, 5, 2193);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1994, 5, 2347);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1995, 5, 2257);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1996, 5, 2243);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1997, 5, 2245);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1998, 5, 2201);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1999, 5, 2277);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2000, 5, 2257);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2001, 5, 2450);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2002, 5, 2437);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2003, 5, 2396);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (2004, 5, 2419);
INSERT INTO "degrees" ("Year", "Campus", "Degrees") VALUES (1990, 6, 2976);
CREATE TABLE "discipline_enrollments" ( 
	"Campus" INTEGER, 
	"Discipline" INTEGER, 
	"Year" INTEGER, 
	"Undergraduate" INTEGER, 
	"Graduate" INTEGER,
	PRIMARY KEY (Campus, Discipline),
	FOREIGN KEY (Campus) REFERENCES Campuses(Id)
);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 4, 2004, 248, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 5, 2004, 811, 73);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 6, 2004, 199, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 7, 2004, 179, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 8, 2004, 293, 422);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 10, 2004, 164, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 11, 2004, 60, 6);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 12, 2004, 457, 35);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 14, 2004, 1153, 6);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 15, 2004, 244, 23);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 17, 2004, 115, 8);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 18, 2004, 102, 7);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 19, 2004, 501, 50);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 20, 2004, 383, 142);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 21, 2004, 584, 32);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (1, 22, 2004, 514, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 4, 2004, 155, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 5, 2004, 364, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 7, 2004, 72, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 10, 2004, 127, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 14, 2004, 516, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 15, 2004, 117, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 17, 2004, 60, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 19, 2004, 207, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 21, 2004, 84, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (2, 22, 2004, 118, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 1, 2004, 380, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 2, 2004, 0, 4);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 3, 2004, 36, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 4, 2004, 381, 27);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 5, 2004, 2264, 46);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 6, 2004, 762, 21);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 7, 2004, 489, 64);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 8, 2004, 637, 181);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 9, 2004, 1298, 25);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 10, 2004, 836, 25);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 11, 2004, 108, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 12, 2004, 426, 60);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 13, 2004, 113, 16);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 14, 2004, 1275, 46);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 15, 2004, 643, 44);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 17, 2004, 141, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 18, 2004, 130, 13);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 19, 2004, 657, 88);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 20, 2004, 774, 108);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 21, 2004, 1264, 107);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (3, 22, 2004, 1665, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 4, 2004, 267, 19);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 5, 2004, 1502, 72);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 6, 2004, 233, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 7, 2004, 315, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 8, 2004, 152, 1535);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 9, 2004, 0, 15);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 10, 2004, 183, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 11, 2004, 114, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 12, 2004, 882, 377);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 13, 2004, 0, 55);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 14, 2004, 1694, 1);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 15, 2004, 274, 148);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 17, 2004, 127, 19);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 18, 2004, 62, 0);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 19, 2004, 546, 147);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 20, 2004, 669, 197);
INSERT INTO "discipline_enrollments" ("Campus", "Discipline", "Year", "Undergraduate", "Graduate") VALUES (4, 21, 2004, 729, 71);
CREATE TABLE "enrollments" ( 
	"Campus" INTEGER, 
	"Year" INTEGER, 
	"TotalEnrollment_AY" INTEGER, 
	"FTE_AY" INTEGER,
	PRIMARY KEY(Campus, Year),
	FOREIGN KEY (Campus) REFERENCES Campuses(Id)
);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1956, 384, 123);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1957, 432, 151);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1958, 422, 178);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1959, 443, 184);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1960, 414, 191);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1961, 434, 203);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1962, 495, 230);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1963, 533, 262);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1964, 518, 238);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1965, 457, 210);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1966, 492, 233);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1967, 560, 281);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1968, 684, 358);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1969, 790, 475);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1970, 1036, 852);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1971, 1757, 1495);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1972, 2263, 1941);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1973, 2719, 2296);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1974, 2847, 2268);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1975, 2982, 2295);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1976, 3070, 2338);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1977, 3107, 2322);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1978, 2927, 2239);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1979, 2956, 2219);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1980, 3115, 2328);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1981, 3220, 2358);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1982, 3256, 2403);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1983, 3326, 2470);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1984, 3501, 2547);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1985, 3720, 2760);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1986, 4183, 3033);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1987, 4494, 3312);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1988, 4810, 3602);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1989, 5117, 3877);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1990, 5300, 3845);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1991, 5440, 4146);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1992, 5313, 4219);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1993, 5178, 4158);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1994, 5029, 4057);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1995, 5121, 4179);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1996, 5256, 4394);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1997, 5445, 4585);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1998, 5578, 4703);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 1999, 6059, 5108);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 2000, 6383, 5358);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 2001, 7027, 5914);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 2002, 7577, 6410);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 2003, 7597, 6358);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (1, 2004, 7470, 6330);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (2, 2002, 771, 562);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (2, 2003, 1606, 1312);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (2, 2004, 2092, 1706);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1935, 680, 654);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1936, 640, 641);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1937, 628, 621);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1938, 754, 692);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1939, 847, 772);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1940, 806, 742);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1941, 654, 594);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1942, 464, 390);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1943, 284, 228);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1944, 314, 249);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1945, 478, 375);
INSERT INTO "enrollments" ("Campus", "Year", "TotalEnrollment_AY", "FTE_AY") VALUES (3, 1946, 950, 881);
CREATE TABLE "faculty" ( 
	"Campus" INTEGER, 
	"Year" INTEGER, 
	"Faculty" REAL,
	FOREIGN KEY (Campus) REFERENCES Campuses(Id) 
);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (1, 2002, 357.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (2, 2002, 48.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (3, 2002, 742.8);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (4, 2002, 449.8);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (5, 2002, 552.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (6, 2002, 694.6);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (7, 2002, 1257.3);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (8, 2002, 435.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (9, 2002, 1429.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (10, 2002, 831.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (11, 2002, 53.8);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (12, 2002, 156.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (13, 2002, 1141.2);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (14, 2002, 873.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (15, 2002, 1102.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (16, 2002, 670.9);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (17, 2002, 1555.7);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (18, 2002, 1173.3);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (19, 2002, 1177.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (20, 2002, 945.6);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (21, 2002, 290.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (22, 2002, 334.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (23, 2002, 319.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (1, 2003, 361.6);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (2, 2003, 92.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (3, 2003, 697.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (4, 2003, 470.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (5, 2003, 526.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (6, 2003, 738.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (7, 2003, 1253.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (8, 2003, 406.2);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (9, 2003, 1388.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (10, 2003, 793.7);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (11, 2003, 53.6);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (12, 2003, 153.9);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (13, 2003, 1163.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (14, 2003, 857.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (15, 2003, 1107.2);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (16, 2003, 660.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (17, 2003, 1447.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (18, 2003, 1116.3);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (19, 2003, 1091.3);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (20, 2003, 935.7);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (21, 2003, 282.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (22, 2003, 315.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (23, 2003, 333.9);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (1, 2004, 346.2);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (2, 2004, 117.7);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (3, 2004, 656.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (4, 2004, 406.2);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (5, 2004, 548.3);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (6, 2004, 809.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (7, 2004, 1111.6);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (8, 2004, 377.9);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (9, 2004, 1328.9);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (10, 2004, 798.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (11, 2004, 78.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (12, 2004, 151.4);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (13, 2004, 1112.1);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (14, 2004, 736.8);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (15, 2004, 1027.6);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (16, 2004, 597.0);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (17, 2004, 1363.5);
INSERT INTO "faculty" ("Campus", "Year", "Faculty") VALUES (18, 2004, 1083.3);
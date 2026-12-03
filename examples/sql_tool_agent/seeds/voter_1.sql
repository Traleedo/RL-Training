PRAGMA foreign_keys=OFF;
CREATE TABLE `AREA_CODE_STATE` (
  `area_code` integer NOT NULL
,  `state` varchar(2) NOT NULL
,  PRIMARY KEY (`area_code`)
);
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (201, 'NJ');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (202, 'DC');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (203, 'CT');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (205, 'AL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (206, 'WA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (207, 'ME');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (208, 'ID');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (209, 'CA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (210, 'TX');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (212, 'NY');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (213, 'CA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (214, 'TX');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (215, 'PA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (216, 'OH');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (217, 'IL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (218, 'MN');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (219, 'IN');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (224, 'IL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (225, 'LA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (228, 'MS');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (229, 'GA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (231, 'MI');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (234, 'OH');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (236, 'VA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (239, 'FL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (240, 'MD');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (248, 'MI');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (251, 'AL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (252, 'NC');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (253, 'WA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (254, 'TX');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (256, 'AL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (260, 'IN');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (262, 'WI');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (267, 'PA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (269, 'MI');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (270, 'KY');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (276, 'VA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (278, 'MI');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (281, 'TX');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (283, 'OH');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (301, 'MD');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (302, 'DE');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (303, 'CO');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (304, 'WV');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (305, 'FL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (307, 'WY');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (308, 'NE');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (309, 'IL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (310, 'CA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (312, 'IL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (313, 'MI');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (314, 'MO');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (315, 'NY');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (316, 'KS');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (317, 'IN');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (318, 'LA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (319, 'IA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (320, 'MN');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (321, 'FL');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (323, 'CA');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (325, 'TX');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (330, 'OH');
INSERT INTO "AREA_CODE_STATE" ("area_code", "state") VALUES (331, 'IL');
CREATE TABLE `CONTESTANTS` (
  `contestant_number` integer
,  `contestant_name` varchar(50) NOT NULL
,  PRIMARY KEY (`contestant_number`)
);
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (1, 'Edwina Burnam');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (2, 'Tabatha Gehling');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (3, 'Kelly Clauss');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (4, 'Jessie Alloway');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (5, 'Alana Bregman');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (6, 'Jessie Eichman');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (7, 'Allie Rogalski');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (8, 'Nita Coster');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (9, 'Kurt Walser');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (10, 'Ericka Dieter');
INSERT INTO "CONTESTANTS" ("contestant_number", "contestant_name") VALUES (11, 'Loraine NygrenTania Mattioli');
CREATE TABLE `VOTES` (
  `vote_id` integer NOT NULL PRIMARY KEY
,  `phone_number` integer NOT NULL
,  `state` varchar(2) NOT NULL
,  `contestant_number` integer NOT NULL
,  `created` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP
, 	FOREIGN KEY (`state`) REFERENCES `AREA_CODE_STATE`(`state`)
, 	FOREIGN KEY (`contestant_number`) REFERENCES `CONTESTANTS`(`contestant_number`)
);
INSERT INTO "VOTES" ("vote_id", "phone_number", "state", "contestant_number", "created") VALUES (1, 7182887233, 'NY', 2, '2018-03-09 19:03:21');
INSERT INTO "VOTES" ("vote_id", "phone_number", "state", "contestant_number", "created") VALUES (2, 7148407040, 'NY', 3, '2018-03-09 19:03:36');
INSERT INTO "VOTES" ("vote_id", "phone_number", "state", "contestant_number", "created") VALUES (3, 6209222712, 'CA', 3, '2018-03-09 19:03:39');
INSERT INTO "VOTES" ("vote_id", "phone_number", "state", "contestant_number", "created") VALUES (5, 5112677315, 'NJ\n', 5, '2018-03-09 19:03:40');
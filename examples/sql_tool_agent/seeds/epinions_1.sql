PRAGMA foreign_keys=OFF;
CREATE TABLE `item` (
  `i_id` integer NOT NULL
,  `title` varchar(20) DEFAULT NULL
,  PRIMARY KEY (`i_id`)
);
INSERT INTO "item" ("i_id", "title") VALUES (0, 'pear');
INSERT INTO "item" ("i_id", "title") VALUES (1, 'orange');
INSERT INTO "item" ("i_id", "title") VALUES (2, 'apple');
INSERT INTO "item" ("i_id", "title") VALUES (3, 'shampoo');
INSERT INTO "item" ("i_id", "title") VALUES (4, 'avocado');
INSERT INTO "item" ("i_id", "title") VALUES (5, 'comb');
INSERT INTO "item" ("i_id", "title") VALUES (6, 'blue hoodie');
INSERT INTO "item" ("i_id", "title") VALUES (7, 'cup');
CREATE TABLE `review` (
  `a_id` integer NOT NULL PRIMARY KEY
,  `u_id` integer NOT NULL
,  `i_id` integer NOT NULL
,  `rating` integer DEFAULT NULL
,  `rank` integer DEFAULT NULL
, 	FOREIGN KEY (`u_id`) REFERENCES `useracct`(`u_id`)
, 	FOREIGN KEY (`i_id`) REFERENCES `item`(`i_id`)
);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (1, 1, 1, 10, 1);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (2, 2, 1, 5, 2);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (3, 1, 4, 7, 3);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (4, 2, 7, 10, 7);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (5, 2, 5, 7, 4);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (6, 1, 3, 5, 5);
INSERT INTO "review" ("a_id", "u_id", "i_id", "rating", "rank") VALUES (7, 2, 7, 6, 6);
CREATE TABLE "trust" (`source_u_id` integer NOT NULL, `target_u_id` integer NOT NULL, `trust` integer NOT NULL, FOREIGN KEY (`source_u_id`) REFERENCES `useracct`(`u_id`), FOREIGN KEY (`target_u_id`) REFERENCES `useracct`(`u_id`));
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (1, 2, 10);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (1, 3, 6);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (2, 4, 8);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (3, 6, 10);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (7, 2, 3);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (7, 5, 2);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (7, 3, 4);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (6, 2, 1);
INSERT INTO "trust" ("source_u_id", "target_u_id", "trust") VALUES (1, 5, 7);
CREATE TABLE `useracct` (
  `u_id` integer NOT NULL
,  `name` varchar(128) DEFAULT NULL
,  PRIMARY KEY (`u_id`)
);
INSERT INTO "useracct" ("u_id", "name") VALUES (1, 'Helen');
INSERT INTO "useracct" ("u_id", "name") VALUES (2, 'Mark');
INSERT INTO "useracct" ("u_id", "name") VALUES (3, 'Terry');
INSERT INTO "useracct" ("u_id", "name") VALUES (4, 'Nancy');
INSERT INTO "useracct" ("u_id", "name") VALUES (5, 'Rosie');
INSERT INTO "useracct" ("u_id", "name") VALUES (6, 'Roxi');
INSERT INTO "useracct" ("u_id", "name") VALUES (7, 'Emily');
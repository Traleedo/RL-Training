PRAGMA foreign_keys=OFF;
CREATE TABLE "camera_lens" (
"id" int,
"brand" text,
"name" text,
"focal_length_mm" real,
"max_aperture" real,
primary key("id")
);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (1, 'Olympus', 'Olympus 15mm f/8.0 Body Cap', 15.0, 8.0);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (2, 'Olympus', 'Olympus M.Zuiko Digital ED 45mm f/1.8', 45.0, 1.8);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (3, 'Olympus', 'Olympus M.Zuiko Digital ED 75mm f/1.8', 75.0, 1.8);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (4, 'Panasonic', 'Panasonic Leica DG Summilux 25mm f /1.4 Asph.', 25.0, 1.4);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (5, 'Panasonic', 'Panasonic Leica DG Nocticron 42.5mm f /1.2', 42.5, 1.2);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (6, 'Panasonic', 'Panasonic Lumix G 150mm f /2.8', 150.0, 2.8);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (7, 'Schneider Kreuznach', 'Schneider Kreuznach Super Angulon 14mm f /2.0', 14.0, 2.0);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (8, 'Schneider Kreuznach', 'Schneider Kreuznach Xenon 30mm f /1.4', 30.0, 1.4);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (9, 'Sigma', 'Sigma 19mm f2.8 DN', 19.0, 2.8);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (10, 'Sigma', 'Sigma 19mm f2.8 EX DN', 19.0, 2.8);
INSERT INTO "camera_lens" ("id", "brand", "name", "focal_length_mm", "max_aperture") VALUES (11, 'Sigma', 'Sigma 30mm f2.8 DN', 30.0, 2.8);
CREATE TABLE "mountain" (
"id" int,
"name" text,
"Height" real,
"Prominence" real,
"Range" text,
"Country" text,
primary key("id")
);
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (1, 'Abune Yosef / Guliba Amba', 4260.0, 1909.0, 'Lasta Massif', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (2, 'Ioll / Yoll', 4220.0, 350.0, 'Kollo Massif', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (3, 'Bada', 4195.0, 1605.0, 'Arsi Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (4, 'Kaka / Kecha / Chiqe', 4193.0, 1215.0, 'Arsi Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (5, 'Jbel Toubkal', 4167.0, 3755.0, 'Toubkal Atlas', 'Morocco');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (6, 'Muhavura', 4127.0, 1530.0, 'Virunga Mountains', 'Rwanda Uganda');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (7, 'Hey / Hay', 4125.0, 660.0, 'Semien Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (8, 'Guna', 4120.0, 1510.0, 'Guna Massif', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (9, 'Choqa / Choke / Birhan', 4100.0, 2225.0, 'Choqa Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (10, 'Ouanoukrim', 4088.0, 420.0, 'Toubkal Atlas', 'Morocco');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (11, 'Chilalo', 4071.0, 610.0, 'Arsi Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (12, 'Mount Cameroon', 4070.0, 3931.0, 'Cameroon line', 'Cameroon');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (13, 'Inatye', 4070.0, 500.0, 'Semien Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (14, 'Ighil Mgoun', 4068.0, 1904.0, 'Central High Atlas', 'Morocco');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (15, 'Weshema / Wasema?', 4030.0, 420.0, 'Bale Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (16, 'Oldoinyo Lesatima', 4001.0, 2081.0, 'Aberdare Range', 'Kenya');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (17, "Jebel n'Tarourt / Tifnout / Iferouane", 3996.0, 910.0, 'Toubkal Atlas', 'Morocco');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (18, 'Muggia', 3950.0, 500.0, 'Lasta Massif', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (19, 'Dubbai', 3941.0, 1540.0, 'Tigray Mountains', 'Ethiopia');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (20, 'Taska n’Zat', 3912.0, 460.0, 'Toubkal Atlas', 'Morocco');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (21, 'Aksouâl', 3903.0, 450.0, 'Toubkal Atlas', 'Morocco');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (22, 'Mount Kinangop', 3902.0, 530.0, 'Aberdare Range', 'Kenya');
INSERT INTO "mountain" ("id", "name", "Height", "Prominence", "Range", "Country") VALUES (23, 'Cimbia', 3900.0, 590.0, 'Kollo Massif', 'Ethiopia');
CREATE TABLE "photos" (
"id" int, 
"camera_lens_id" int,
"mountain_id" int,
"color" text, 
"name" text,
primary key("id"),
foreign key("camera_lens_id") references `camera_lens`("id"),
foreign key("mountain_id") references `mountain`("id")
);
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (1, 1, 20, 'RBG', 'monkey');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (2, 10, 2, 'RBG', 'rabbits');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (3, 10, 1, 'Black/White', 'deers');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (4, 1, 10, 'RBG', 'grass');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (5, 5, 14, 'RBG', 'cloud');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (6, 6, 12, 'RBG', 'sunset');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (7, 7, 12, 'RBG', 'river');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (8, 7, 12, 'Black/White', 'wolfs');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (9, 10, 14, 'RBG', 'the mountain');
INSERT INTO "photos" ("id", "camera_lens_id", "mountain_id", "color", "name") VALUES (10, 10, 20, 'RBG', 'life');
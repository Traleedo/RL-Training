PRAGMA foreign_keys=OFF;
CREATE TABLE "district" (
"District_ID" int,
"District_name" text,
"Headquartered_City" text,
"City_Population" real,
"City_Area" real,
PRIMARY KEY ("District_ID")
);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (1, 'Attock District', 'Attock City', 94620.0, 20.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (2, 'Bahawalnagar District', 'Bahawalnagar City', 134936.0, 13.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (3, 'Bahawalpur District', 'Bahawalpur City', 530438.0, 38.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (4, 'Bhakkar District', 'Bhakkar City', 89380.0, 15.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (5, 'Chakwal District', 'Chakwal City', 113524.0, 10.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (6, 'Chiniot District', 'Chiniot City', 219254.0, 12.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (7, 'Dera Ghazi Khan District', 'Dera Ghazi Khan City', 464742.0, 22.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (8, 'Faisalabad District', 'Faisalabad City', 2793721.0, 147.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (9, 'Gujranwala District', 'Gujranwala City', 1526168.0, 75.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (10, 'Gujrat District', 'Gujrat City', 328512.0, 25.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (11, 'Hafizabad District', 'Hafizabad City', 165936.0, 10.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (12, 'Jhang District', 'Jhang City', 365198.0, 28.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (13, 'Jhelum District', 'Jhelum City', 172073.0, 22.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (14, 'Kasur District', 'Kasur City', 314617.0, 18.0);
INSERT INTO "district" ("District_ID", "District_name", "Headquartered_City", "City_Population", "City_Area") VALUES (15, 'Khanewal District', 'Khanewal City', 165038.0, 17.0);
CREATE TABLE "product" (
"product_id" int,
"product" text,
"dimensions" text,
"dpi" real,
"pages_per_minute_color" real,
"max_page_size" text,
"interface" text,
PRIMARY KEY ("product_id")
);
INSERT INTO "product" ("product_id", "product", "dimensions", "dpi", "pages_per_minute_color", "max_page_size", "interface") VALUES (1, 'Fujitsu fi-6130 A4 Series Scanner', '301 x 160 x 158', 600.0, 30.0, 'A4', 'USB 2.0');
INSERT INTO "product" ("product_id", "product", "dimensions", "dpi", "pages_per_minute_color", "max_page_size", "interface") VALUES (2, 'Plustek MobileOffice D28 Corporate', '303 x 94 x 60', 600.0, 28.0, 'A4', 'USB 2.0');
INSERT INTO "product" ("product_id", "product", "dimensions", "dpi", "pages_per_minute_color", "max_page_size", "interface") VALUES (3, 'Xerox Travel Scanner 100', '289 x 51 x 38', 600.0, 4.0, 'A4', 'USB 2.0');
INSERT INTO "product" ("product_id", "product", "dimensions", "dpi", "pages_per_minute_color", "max_page_size", "interface") VALUES (4, 'ScanShell 3000DN', '300 x 50 x 45', 600.0, 3.0, 'A4', 'USB 2.0');
INSERT INTO "product" ("product_id", "product", "dimensions", "dpi", "pages_per_minute_color", "max_page_size", "interface") VALUES (5, 'Canon imageFORMULA P-150', '280 x 95 x 40', 600.0, 10.0, '216mm x 356mm', 'USB 2.0');
INSERT INTO "product" ("product_id", "product", "dimensions", "dpi", "pages_per_minute_color", "max_page_size", "interface") VALUES (6, 'Canon DR-2080C', '298 x 209 x 99', 600.0, 36.0, '216mm x 355mm', 'USB 2.0');
CREATE TABLE "store" (
"Store_ID" int,
"Store_Name" text,
"Type" text,
"Area_size" real,
"Number_of_product_category" real,
"Ranking" int,
PRIMARY KEY ("Store_ID")
);
INSERT INTO "store" ("Store_ID", "Store_Name", "Type", "Area_size", "Number_of_product_category", "Ranking") VALUES (1, 'Miramichi', 'City Mall', 179.84, 17811.0, 2);
INSERT INTO "store" ("Store_ID", "Store_Name", "Type", "Area_size", "Number_of_product_category", "Ranking") VALUES (2, 'Neguac', 'Village Store', 26.69, 1678.0, 3);
INSERT INTO "store" ("Store_ID", "Store_Name", "Type", "Area_size", "Number_of_product_category", "Ranking") VALUES (3, 'Rogersville', 'Village Store', 7.23, 1170.0, 1);
INSERT INTO "store" ("Store_ID", "Store_Name", "Type", "Area_size", "Number_of_product_category", "Ranking") VALUES (4, 'Blackville', 'Village Store', 21.73, 990.0, 10);
INSERT INTO "store" ("Store_ID", "Store_Name", "Type", "Area_size", "Number_of_product_category", "Ranking") VALUES (5, 'Doaktown', 'City Mall', 28.74, 793.0, 9);
CREATE TABLE "store_district" (
"Store_ID" int,
"District_ID" int,
PRIMARY KEY ("Store_ID"),
FOREIGN KEY (`Store_ID`) REFERENCES `store`(`Store_ID`),
FOREIGN KEY (`District_ID`) REFERENCES `district`(`District_ID`)
);
INSERT INTO "store_district" ("Store_ID", "District_ID") VALUES (1, 15);
INSERT INTO "store_district" ("Store_ID", "District_ID") VALUES (2, 15);
INSERT INTO "store_district" ("Store_ID", "District_ID") VALUES (3, 11);
INSERT INTO "store_district" ("Store_ID", "District_ID") VALUES (4, 4);
INSERT INTO "store_district" ("Store_ID", "District_ID") VALUES (5, 3);
CREATE TABLE "store_product" (
"Store_ID" int,
"Product_ID" int,
PRIMARY KEY ("Store_ID","Product_ID"),
FOREIGN KEY (`Store_ID`) REFERENCES `store`(`Store_ID`),
FOREIGN KEY (`Product_ID`) REFERENCES `product`(`Product_ID`)
);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (1, 1);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (1, 2);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (1, 3);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (1, 4);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (1, 6);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (2, 1);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (3, 2);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (2, 3);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (3, 4);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (2, 6);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (5, 1);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (5, 2);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (5, 3);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (5, 4);
INSERT INTO "store_product" ("Store_ID", "Product_ID") VALUES (5, 6);
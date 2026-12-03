PRAGMA foreign_keys=OFF;
CREATE TABLE advisor
	(s_ID			varchar(5),
	 i_ID			varchar(5),
	 primary key (s_ID),
	 foreign key (i_ID) references instructor (ID)
		on delete set null,
	 foreign key (s_ID) references student (ID)
		on delete cascade
	);
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('24746', '19368');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('79352', '95030');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('76672', '22591');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('14182', '77346');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('44985', '31955');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('96052', '73623');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('35175', '90643');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('44271', '58558');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('40897', '73623');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('92839', '25946');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('79329', '58558');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('97101', '48570');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('24865', '6569');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('36052', '31955');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('98940', '99052');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('21395', '58558');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('55859', '28097');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('74016', '74420');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('93061', '64871');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('94998', '50330');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('30772', '57180');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('1968', '3335');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('90567', '48507');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('49611', '58558');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('81538', '59795');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('68999', '6569');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('74639', '41930');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('66054', '25946');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('792', '48507');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('60267', '81991');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('17769', '36897');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('39580', '3199');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('89106', '15347');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('37856', '25946');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('58307', '48507');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('57985', '52647');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('72014', '22591');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('2795', '28400');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('89000', '58558');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('46442', '48570');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('60040', '15347');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('19791', '59795');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('4582', '64871');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('108', '77346');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('1533', '50885');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('7123', '65931');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('44584', '64871');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('32954', '90376');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('98056', '73623');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('76953', '79081');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('81884', '3199');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('22057', '48507');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('21126', '52647');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('82918', '81991');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('4173', '25946');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('83022', '64871');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('25525', '96895');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('75040', '80759');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('31624', '41930');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('64893', '96895');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('59920', '72553');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('38602', '77346');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('21401', '79081');
INSERT INTO "advisor" ("s_ID", "i_ID") VALUES ('93004', '15347');
CREATE TABLE classroom
	(building		varchar(15),
	 room_number		varchar(7),
	 capacity		numeric(4,0),
	 primary key (building, room_number)
	);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Lamberton', '134', 10);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Chandler', '375', 10);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Fairchild', '145', 27);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Nassau', '45', 92);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Grace', '40', 34);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Whitman', '134', 120);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Lamberton', '143', 10);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Taylor', '812', 115);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Saucon', '113', 109);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Painter', '86', 97);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Alumni', '547', 26);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Alumni', '143', 47);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Drown', '757', 18);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Saucon', '180', 15);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Whitman', '434', 32);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Saucon', '844', 24);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Bronfman', '700', 12);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Polya', '808', 28);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Gates', '707', 65);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Gates', '314', 10);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Main', '45', 30);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Taylor', '183', 71);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Power', '972', 10);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Garfield', '119', 59);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Rathbone', '261', 60);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Stabler', '105', 113);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Power', '717', 12);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Main', '425', 22);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Lambeau', '348', 51);
INSERT INTO "classroom" ("building", "room_number", "capacity") VALUES ('Chandler', '804', 11);
CREATE TABLE course
	(course_id		varchar(8),
	 title			varchar(50),
	 dept_name		varchar(20) NULL,
	 credits		numeric(2,0) check (credits > 0),
	 primary key (course_id),
    FOREIGN KEY (dept_name)
    REFERENCES `department` (dept_name)
    ON DELETE SET NULL
--    ON UPDATE NO ACTION
--    foreign key (dept_name) references department
-- on delete set null
   );
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('787', 'C  Programming', 'Mech. Eng.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('238', 'The Music of Donovan', 'Mech. Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('608', 'Electron Microscopy', 'Mech. Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('539', 'International Finance', 'Comp. Sci.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('278', 'Greek Tragedy', 'Statistics', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('972', 'Greek Tragedy', 'Psychology', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('391', 'Virology', 'Biology', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('814', 'Compiler Design', 'Elec. Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('272', 'Geology', 'Mech. Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('612', 'Mobile Computing', 'Physics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('237', 'Surfing', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('313', 'International Trade', 'Marketing', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('887', 'Latin', 'Mech. Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('328', 'Composition and Literature', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('984', 'Music of the 50s', 'History', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('241', 'Biostatistics', 'Geology', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('338', 'Graph Theory', 'Psychology', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('400', 'Visual BASIC', 'Psychology', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('760', 'How to Groom your Cat', 'Accounting', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('629', 'Finite Element Analysis', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('762', 'The Monkeys', 'History', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('242', 'Rock and Roll', 'Marketing', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('482', 'FOCAL Programming', 'Psychology', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('581', 'Calculus', 'Pol. Sci.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('843', 'Environmental Law', 'Math', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('679', 'The Beatles', 'Math', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('704', 'Marine Mammals', 'Geology', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('774', 'Game Programming', 'Cybernetics', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('591', 'Shakespeare', 'Pol. Sci.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('319', 'World History', 'Finance', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('960', 'Tort Law', 'Civil Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('274', 'Corporate Law', 'Comp. Sci.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('426', 'Video Gaming', 'Finance', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('852', 'World History', 'Athletics', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('408', 'Bankruptcy', 'Accounting', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('808', 'Organic Chemistry', 'English', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('902', 'Existentialism', 'Finance', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('730', 'Quantum Mechanics', 'Elec. Eng.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('362', 'Embedded Systems', 'Finance', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('341', 'Quantum Mechanics', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('582', 'Marine Mammals', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('867', 'The IBM 360 Architecture', 'History', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('169', 'Marine Mammals', 'Elec. Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('680', 'Electricity and Magnetism', 'Civil Eng.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('227', 'Elastic Structures', 'Languages', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('991', 'Transaction Processing', 'Psychology', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('366', 'Computational Biology', 'English', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('376', 'Cost Accounting', 'Physics', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('489', 'Journalism', 'Astronomy', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('663', 'Geology', 'Psychology', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('461', 'Physical Chemistry', 'Math', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('105', 'Image Processing', 'Astronomy', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('407', 'Industrial Organization', 'Languages', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('254', 'Security', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('998', 'Immunology', 'Civil Eng.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('457', 'Systems Software', 'History', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('401', 'Sanitary Engineering', 'Athletics', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('127', 'Thermodynamics', 'Geology', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('399', 'RPG Programming', 'Pol. Sci.', 4);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('949', 'Japanese', 'Comp. Sci.', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('496', 'Aquatic Chemistry', 'Cybernetics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('334', 'International Trade', 'Athletics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('544', 'Differential Geometry', 'Statistics', 3);
INSERT INTO "course" ("course_id", "title", "dept_name", "credits") VALUES ('451', 'Database System Concepts', 'Pol. Sci.', 4);
CREATE TABLE department
	(dept_name		varchar(20),
	 building		varchar(15),
	 budget		        numeric(12,2) check (budget > 0),
	 primary key (dept_name)
	);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Civil Eng.', 'Chandler', 255041.46);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Biology', 'Candlestick', 647610.55);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('History', 'Taylor', 699140.86);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Physics', 'Wrigley', 942162.76);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Marketing', 'Lambeau', 210627.58);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Pol. Sci.', 'Whitman', 573745.09);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('English', 'Palmer', 611042.66);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Accounting', 'Saucon', 441840.92);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Comp. Sci.', 'Lamberton', 106378.69);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Languages', 'Linderman', 601283.6);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Finance', 'Candlestick', 866831.75);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Geology', 'Palmer', 406557.93);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Cybernetics', 'Mercer', 794541.46);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Astronomy', 'Taylor', 617253.94);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Athletics', 'Bronfman', 734550.7);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Statistics', 'Taylor', 395051.74);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Psychology', 'Thompson', 848175.04);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Math', 'Brodhead', 777605.11);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Elec. Eng.', 'Main', 276527.61);
INSERT INTO "department" ("dept_name", "building", "budget") VALUES ('Mech. Eng.', 'Rauch', 520350.65);
CREATE TABLE instructor
	(ID			varchar(5),
	 name			varchar(20) not null,
	 dept_name		varchar(20),
	 salary			numeric(8,2) check (salary > 29000),
	 primary key (ID),
	 foreign key (dept_name) references department (dept_name)
		on delete set null
	);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('63395', 'McKinnon', 'Cybernetics', 94333.99);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('78699', 'Pingr', 'Statistics', 59303.62);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('96895', 'Mird', 'Marketing', 119921.41);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('4233', 'Luo', 'English', 88791.45);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('4034', 'Murata', 'Athletics', 61387.56);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('50885', 'Konstantinides', 'Languages', 32570.5);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('79653', 'Levine', 'Elec. Eng.', 89805.83);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('50330', 'Shuming', 'Physics', 108011.81);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('80759', 'Queiroz', 'Biology', 45538.32);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('73623', 'Sullivan', 'Elec. Eng.', 90038.09);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('97302', 'Bertolino', 'Mech. Eng.', 51647.57);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('57180', 'Hau', 'Accounting', 43966.29);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('74420', 'Voronina', 'Physics', 121141.99);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('35579', 'Soisalon-Soininen', 'Psychology', 62579.61);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('31955', 'Moreira', 'Accounting', 71351.42);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('37687', 'Arias', 'Statistics', 104563.38);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('6569', 'Mingoz', 'Finance', 105311.38);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('16807', 'Yazdi', 'Athletics', 98333.65);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('14365', 'Lembr', 'Accounting', 32241.56);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('90643', 'Choll', 'Statistics', 57807.09);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('81991', 'Valtchev', 'Biology', 77036.18);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('95030', 'Arinb', 'Statistics', 54805.11);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('15347', 'Bawa', 'Athletics', 72140.88);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('74426', 'Kenje', 'Marketing', 106554.73);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('42782', 'Vicentino', 'Elec. Eng.', 34272.67);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('58558', 'Dusserre', 'Marketing', 66143.25);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('63287', 'Jaekel', 'Athletics', 103146.87);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('59795', 'Desyl', 'Languages', 48803.38);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('22591', 'DAgostino', 'Psychology', 59706.49);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('48570', 'Sarkar', 'Pol. Sci.', 87549.8);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('79081', 'Ullman ', 'Accounting', 47307.1);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('52647', 'Bancilhon', 'Pol. Sci.', 87958.01);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('25946', 'Liley', 'Languages', 90891.69);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('36897', 'Morris', 'Marketing', 43770.36);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('72553', 'Yin', 'English', 46397.59);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('3199', 'Gustafsson', 'Elec. Eng.', 82534.37);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('34175', 'Bondi', 'Comp. Sci.', 115469.11);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('48507', 'Lent', 'Mech. Eng.', 107978.47);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('65931', 'Pimenta', 'Cybernetics', 79866.95);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('3335', 'Bourrier', 'Comp. Sci.', 80797.83);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('64871', 'Gutierrez', 'Statistics', 45310.53);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('95709', 'Sakurai', 'English', 118143.98);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('43779', 'Romero', 'Astronomy', 79070.08);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('77346', 'Mahmoud', 'Geology', 99382.59);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('28097', 'Kean', 'English', 35023.18);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('90376', 'Bietzk', 'Cybernetics', 117836.5);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('28400', 'Atanassov', 'Statistics', 84982.92);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('41930', 'Tung', 'Athletics', 50482.03);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('19368', 'Wieland', 'Pol. Sci.', 124651.41);
INSERT INTO "instructor" ("ID", "name", "dept_name", "salary") VALUES ('99052', 'Dale', 'Cybernetics', 93348.83);
CREATE TABLE prereq
	(course_id		varchar(8),
	 prereq_id		varchar(8),
	 primary key (course_id, prereq_id),
	 foreign key (course_id) references course (course_id)
		on delete cascade,
	 foreign key (prereq_id) references course (course_id)
	);
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('376', '130');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('760', '169');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('403', '345');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('353', '647');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('629', '139');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('608', '864');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('158', '408');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('496', '489');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('241', '486');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('958', '969');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('591', '403');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('656', '659');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('864', '634');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('559', '500');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('209', '780');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('603', '735');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('804', '947');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('545', '947');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('353', '694');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('692', '761');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('774', '258');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('747', '927');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('496', '416');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('544', '702');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('608', '421');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('313', '731');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('258', '137');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('486', '371');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('224', '227');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('972', '958');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('359', '694');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('998', '319');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('392', '875');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('443', '852');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('324', '408');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('805', '774');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('242', '304');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('795', '123');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('169', '603');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('774', '769');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('958', '735');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('692', '426');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('958', '139');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('663', '998');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('586', '468');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('254', '877');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('802', '666');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('820', '371');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('902', '130');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('362', '242');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('359', '818');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('664', '489');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('276', '403');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('582', '487');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('694', '254');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('841', '818');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('852', '133');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('843', '324');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('810', '966');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('628', '340');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('242', '594');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('292', '399');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('618', '352');
INSERT INTO "prereq" ("course_id", "prereq_id") VALUES ('664', '704');
CREATE TABLE section
	(course_id		varchar(8),
         sec_id			varchar(8),
	 semester		varchar(6)
		check (semester in ('Fall', 'Winter', 'Spring', 'Summer')),
	 year			numeric(4,0) check (year > 1701 and year < 2100),
	 building		varchar(15),
	 room_number		varchar(7),
	 time_slot_id		varchar(4),
	 primary key (course_id, sec_id, semester, year),
	 foreign key (course_id) references course (course_id)
		on delete cascade,
	 foreign key (building, room_number) references classroom (building, room_number)
		on delete set null
	);
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('313', '1', 'Fall', 2010, 'Chandler', '804', 'N');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('747', '1', 'Spring', 2004, 'Gates', '314', 'K');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('443', '1', 'Spring', 2010, 'Whitman', '434', 'O');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('893', '1', 'Fall', 2007, 'Fairchild', '145', 'B');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('663', '1', 'Spring', 2005, 'Fairchild', '145', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('457', '1', 'Spring', 2001, 'Saucon', '844', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('445', '1', 'Spring', 2001, 'Alumni', '547', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('559', '1', 'Fall', 2002, 'Lamberton', '134', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('239', '1', 'Fall', 2006, 'Taylor', '183', 'C');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('802', '1', 'Spring', 2003, 'Saucon', '113', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('158', '1', 'Fall', 2008, 'Whitman', '434', 'F');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('735', '1', 'Spring', 2003, 'Drown', '757', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('237', '1', 'Spring', 2008, 'Power', '717', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('338', '1', 'Spring', 2007, 'Fairchild', '145', 'G');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('376', '1', 'Fall', 2006, 'Power', '717', 'K');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('927', '1', 'Fall', 2002, 'Saucon', '180', 'F');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('692', '1', 'Spring', 2010, 'Taylor', '183', 'I');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('867', '1', 'Fall', 2006, 'Taylor', '183', 'E');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('561', '1', 'Fall', 2006, 'Main', '45', 'L');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('604', '1', 'Spring', 2009, 'Bronfman', '700', 'N');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('974', '1', 'Fall', 2003, 'Polya', '808', 'H');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('959', '1', 'Fall', 2006, 'Saucon', '180', 'M');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('702', '1', 'Spring', 2001, 'Saucon', '113', 'O');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('631', '1', 'Spring', 2007, 'Taylor', '183', 'E');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('334', '1', 'Fall', 2009, 'Taylor', '812', 'O');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('274', '1', 'Fall', 2002, 'Main', '425', 'N');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('366', '1', 'Fall', 2005, 'Saucon', '844', 'O');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('545', '1', 'Fall', 2001, 'Saucon', '180', 'P');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('486', '1', 'Fall', 2009, 'Whitman', '134', 'K');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('426', '1', 'Spring', 2006, 'Lamberton', '134', 'G');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('258', '1', 'Fall', 2007, 'Main', '45', 'K');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('972', '1', 'Spring', 2009, 'Taylor', '183', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('349', '1', 'Spring', 2008, 'Saucon', '113', 'K');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('415', '1', 'Fall', 2010, 'Lamberton', '134', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('137', '1', 'Spring', 2002, 'Fairchild', '145', 'I');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('304', '1', 'Fall', 2009, 'Lamberton', '143', 'H');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('468', '1', 'Fall', 2005, 'Lambeau', '348', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('748', '1', 'Fall', 2003, 'Saucon', '180', 'L');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('694', '1', 'Fall', 2002, 'Alumni', '143', 'O');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('345', '1', 'Spring', 2008, 'Taylor', '183', 'A');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('352', '1', 'Spring', 2006, 'Lambeau', '348', 'M');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('581', '1', 'Spring', 2005, 'Alumni', '547', 'G');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('493', '1', 'Spring', 2010, 'Lamberton', '134', 'H');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('795', '1', 'Spring', 2004, 'Lamberton', '143', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('793', '1', 'Spring', 2002, 'Nassau', '45', 'F');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('237', '2', 'Fall', 2009, 'Fairchild', '145', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('362', '1', 'Fall', 2005, 'Lamberton', '143', 'I');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('642', '1', 'Fall', 2004, 'Saucon', '113', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('808', '1', 'Fall', 2003, 'Polya', '808', 'M');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('679', '1', 'Spring', 2010, 'Saucon', '844', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('629', '1', 'Spring', 2003, 'Stabler', '105', 'F');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('400', '1', 'Spring', 2007, 'Lambeau', '348', 'M');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('599', '1', 'Spring', 2003, 'Chandler', '804', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('760', '1', 'Spring', 2004, 'Garfield', '119', 'A');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('843', '1', 'Fall', 2010, 'Fairchild', '145', 'J');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('200', '1', 'Spring', 2007, 'Saucon', '180', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('443', '2', 'Spring', 2002, 'Gates', '707', 'K');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('612', '1', 'Fall', 2007, 'Lamberton', '143', 'G');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('169', '1', 'Spring', 2007, 'Gates', '314', 'A');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('791', '1', 'Spring', 2006, 'Polya', '808', 'H');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('867', '2', 'Fall', 2010, 'Lamberton', '134', 'M');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('489', '1', 'Fall', 2007, 'Lamberton', '143', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('158', '2', 'Spring', 2008, 'Taylor', '812', 'D');
INSERT INTO "section" ("course_id", "sec_id", "semester", "year", "building", "room_number", "time_slot_id") VALUES ('242', '1', 'Fall', 2009, 'Fairchild', '145', 'C');
CREATE TABLE student
	(ID			varchar(5),
	 name			varchar(20) not null,
	 dept_name		varchar(20),
	 tot_cred		numeric(3,0) check (tot_cred >= 0),
	 primary key (ID),
	 foreign key (dept_name) references department (dept_name)
		on delete set null
	);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('24746', 'Schrefl', 'History', 4);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('79352', 'Rumat', 'Finance', 100);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('76672', 'Miliko', 'Statistics', 116);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('14182', 'Moszkowski', 'Civil Eng.', 73);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('44985', 'Prieto', 'Biology', 91);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('96052', 'Marcol', 'Cybernetics', 15);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('35175', 'Quimby', 'History', 4);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('44271', 'Sowerby', 'English', 108);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('40897', 'Coppens', 'Math', 58);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('92839', 'Cirsto', 'Math', 115);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('79329', 'Velikovs', 'Marketing', 110);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('97101', 'Marek', 'Psychology', 53);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('24865', 'Tran-', 'Marketing', 116);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('36052', 'Guerra', 'Elec. Eng.', 59);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('98940', 'Hawthorne', 'Marketing', 78);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('21395', 'Leuen', 'Math', 43);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('55859', 'Eguchi', 'Astronomy', 14);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('74016', 'Moei', 'Elec. Eng.', 15);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('93061', 'Alfaro', 'Elec. Eng.', 69);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('94998', 'Krishnakumar', 'Physics', 81);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('30772', 'Inoue', 'Math', 18);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('1968', 'Sahm', 'Finance', 4);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('90567', 'Tomason', 'Pol. Sci.', 118);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('49611', 'Karande', 'Astronomy', 57);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('81538', 'Wunderli', 'Languages', 117);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('68999', 'Greve', 'Psychology', 113);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('74639', 'Cerime', 'Accounting', 35);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('66054', 'Crick', 'Comp. Sci.', 86);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('792', 'Hashimoto', 'Athletics', 102);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('60267', 'Dage', 'Physics', 7);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('17769', 'Pearlman', 'Biology', 45);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('39580', 'Macias', 'Psychology', 128);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('89106', 'Dawson', 'Mech. Eng.', 88);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('37856', 'Gay', 'Statistics', 92);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('58307', 'Tiamp', 'Pol. Sci.', 63);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('57985', 'Weller', 'Geology', 45);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('72014', 'Kee', 'Languages', 57);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('2795', 'Milner', 'Finance', 8);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('89000', 'Guthk', 'Finance', 80);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('46442', 'Kagd', 'Cybernetics', 61);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('60040', 'Samel', 'Math', 100);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('19791', 'Vanrell', 'Comp. Sci.', 61);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('4582', 'Zaniolo', 'Math', 0);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('108', 'Dhav', 'Biology', 80);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('1533', 'She', 'Statistics', 29);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('7123', 'Holn', 'Math', 27);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('44584', 'Agar', 'Geology', 58);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('32954', 'Curutchet', 'Languages', 121);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('98056', 'Di', 'Civil Eng.', 81);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('76953', 'Lemoine', 'Athletics', 60);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('81884', 'Kereth', 'Accounting', 96);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('22057', 'Cal', 'Cybernetics', 20);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('21126', 'McCarter', 'Cybernetics', 38);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('82918', 'Yemini', 'Statistics', 43);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('4173', 'Erol', 'Statistics', 21);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('83022', 'Chyr', 'Math', 10);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('25525', 'Moreira', 'Comp. Sci.', 107);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('75040', 'Kruglyak', 'Pol. Sci.', 99);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('31624', 'Keuk', 'Geology', 107);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('64893', 'Katzenb', 'Statistics', 78);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('59920', 'Dano', 'Civil Eng.', 16);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('38602', 'Torres', 'Cybernetics', 108);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('21401', 'Garze', 'Physics', 92);
INSERT INTO "student" ("ID", "name", "dept_name", "tot_cred") VALUES ('93004', 'Gibbs', 'Finance', 129);
CREATE TABLE takes
	(ID			varchar(5),
	 course_id		varchar(8),
	 sec_id			varchar(8),
	 semester		varchar(6),
	 year			numeric(4,0),
	 grade		        varchar(2),
	 primary key (ID, course_id, sec_id, semester, year),
	 foreign key (course_id,sec_id, semester, year) references section (course_id, sec_id, semester, year)
		on delete cascade,
	 foreign key (ID) references student (ID)
		on delete cascade
	);
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('65901', '401', '1', 'Fall', 2003, 'C-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('24932', '802', '1', 'Spring', 2003, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('61332', '200', '1', 'Spring', 2007, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('73492', '760', '1', 'Spring', 2004, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('65715', '843', '1', 'Fall', 2010, 'B+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('58300', '408', '1', 'Spring', 2007, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('760', '571', '1', 'Spring', 2004, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('69730', '313', '1', 'Fall', 2010, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('94836', '626', '1', 'Fall', 2006, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('49391', '603', '1', 'Fall', 2003, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('48850', '457', '1', 'Spring', 2001, 'C-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('68999', '169', '1', 'Spring', 2007, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('53469', '169', '1', 'Spring', 2007, 'C ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('74016', '747', '1', 'Spring', 2004, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('49073', '496', '1', 'Fall', 2001, 'C-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('52866', '795', '1', 'Spring', 2004, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('83314', '960', '1', 'Fall', 2009, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('70359', '599', '1', 'Spring', 2003, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('88993', '313', '1', 'Fall', 2010, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('97042', '192', '1', 'Fall', 2002, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('33460', '482', '1', 'Fall', 2005, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('81207', '239', '1', 'Fall', 2006, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('68010', '972', '1', 'Spring', 2009, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('15517', '489', '1', 'Fall', 2007, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('8957', '561', '1', 'Fall', 2006, 'C ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('8986', '927', '1', 'Fall', 2002, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('7956', '692', '1', 'Spring', 2010, 'C ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('792', '972', '1', 'Spring', 2009, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('84189', '791', '1', 'Spring', 2006, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('92659', '527', '1', 'Fall', 2004, 'C ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('22198', '612', '1', 'Fall', 2007, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('8957', '696', '1', 'Spring', 2002, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('36244', '401', '1', 'Fall', 2003, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('97658', '545', '1', 'Fall', 2001, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('89104', '352', '1', 'Spring', 2006, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('5393', '791', '1', 'Spring', 2006, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('80248', '793', '1', 'Spring', 2002, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('30222', '962', '1', 'Spring', 2008, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('64155', '421', '1', 'Fall', 2004, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('99660', '242', '1', 'Fall', 2009, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('8517', '802', '1', 'Spring', 2003, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('31820', '468', '2', 'Fall', 2007, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('46769', '334', '1', 'Fall', 2009, 'C-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('43505', '867', '1', 'Fall', 2006, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('79589', '158', '2', 'Spring', 2008, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('70235', '489', '1', 'Fall', 2007, 'C ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('11126', '304', '1', 'Fall', 2009, 'B+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('27366', '443', '1', 'Spring', 2010, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('3576', '338', '1', 'Spring', 2007, 'A-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('3127', '843', '1', 'Fall', 2010, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('39619', '362', '2', 'Fall', 2006, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('33651', '200', '1', 'Spring', 2007, 'C-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('62520', '702', '1', 'Spring', 2001, 'C-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('86573', '486', '1', 'Fall', 2009, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('792', '663', '1', 'Spring', 2005, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('27528', '313', '1', 'Fall', 2010, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('52945', '626', '1', 'Fall', 2006, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('37103', '581', '1', 'Spring', 2005, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('11126', '401', '1', 'Fall', 2003, 'B-');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('62152', '105', '1', 'Fall', 2009, 'C+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('3127', '791', '1', 'Spring', 2006, 'B ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('2848', '445', '1', 'Spring', 2001, 'A ');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('20985', '304', '1', 'Fall', 2009, 'A+');
INSERT INTO "takes" ("ID", "course_id", "sec_id", "semester", "year", "grade") VALUES ('69628', '426', '1', 'Spring', 2006, 'B ');
CREATE TABLE teaches
	(ID			varchar(5),
	 course_id		varchar(8),
	 sec_id			varchar(8),
	 semester		varchar(6),
	 year			numeric(4,0),
	 primary key (ID, course_id, sec_id, semester, year),
	 foreign key (course_id,sec_id, semester, year) references section (course_id, sec_id, semester, year)
		on delete cascade,
	 foreign key (ID) references instructor (ID)
		on delete cascade
	);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('34175', '747', '1', 'Spring', 2004);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('3199', '169', '1', 'Spring', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '445', '1', 'Spring', 2001);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('28097', '808', '1', 'Fall', 2003);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('22591', '962', '1', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('90376', '158', '1', 'Fall', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('3199', '561', '1', 'Fall', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('34175', '274', '1', 'Fall', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('34175', '571', '1', 'Spring', 2004);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('79081', '345', '1', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('80759', '559', '1', 'Fall', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('22591', '991', '1', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('22591', '400', '2', 'Fall', 2003);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('74420', '376', '1', 'Fall', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('73623', '694', '1', 'Fall', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '137', '1', 'Spring', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('95709', '270', '1', 'Spring', 2010);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('36897', '795', '1', 'Spring', 2004);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('74420', '443', '2', 'Spring', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('77346', '486', '1', 'Fall', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('79081', '408', '1', 'Spring', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '362', '3', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '527', '1', 'Fall', 2004);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('41930', '401', '1', 'Fall', 2003);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('79081', '408', '2', 'Spring', 2003);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('77346', '493', '1', 'Spring', 2010);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('4233', '679', '1', 'Spring', 2010);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('99052', '237', '2', 'Fall', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('95709', '258', '1', 'Fall', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('63287', '334', '1', 'Fall', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('28097', '366', '1', 'Fall', 2005);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('19368', '581', '1', 'Spring', 2005);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('42782', '793', '1', 'Spring', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('74420', '959', '1', 'Fall', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('41930', '421', '1', 'Fall', 2004);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '426', '1', 'Spring', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '362', '2', 'Fall', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('77346', '864', '1', 'Spring', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('3335', '960', '1', 'Fall', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('43779', '105', '1', 'Fall', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('48507', '626', '1', 'Fall', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('99052', '893', '1', 'Fall', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('22591', '663', '1', 'Spring', 2005);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('25946', '192', '1', 'Fall', 2002);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('6569', '349', '1', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('99052', '237', '1', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('22591', '972', '1', 'Spring', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('77346', '704', '1', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('36897', '242', '1', 'Fall', 2009);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('99052', '158', '2', 'Spring', 2008);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('19368', '545', '1', 'Fall', 2001);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('36897', '791', '1', 'Spring', 2006);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('22591', '642', '1', 'Fall', 2004);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('95709', '468', '1', 'Fall', 2005);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('3335', '949', '1', 'Fall', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('99052', '748', '1', 'Fall', 2003);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('43779', '489', '1', 'Fall', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('28400', '603', '1', 'Fall', 2003);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('81991', '415', '1', 'Fall', 2010);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('48570', '867', '2', 'Fall', 2010);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('3199', '631', '1', 'Spring', 2007);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('74420', '443', '1', 'Spring', 2010);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('81991', '702', '1', 'Spring', 2001);
INSERT INTO "teaches" ("ID", "course_id", "sec_id", "semester", "year") VALUES ('14365', '843', '1', 'Fall', 2010);
CREATE TABLE time_slot
	(time_slot_id		varchar(4),
	 day			varchar(1),
	 start_hr		numeric(2) check (start_hr >= 0 and start_hr < 24),
	 start_min		numeric(2) check (start_min >= 0 and start_min < 60),
	 end_hr			numeric(2) check (end_hr >= 0 and end_hr < 24),
	 end_min		numeric(2) check (end_min >= 0 and end_min < 60),
	 primary key (time_slot_id, day, start_hr, start_min)
	);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('A', 'M', 8, 0, 8, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('A', 'W', 8, 0, 8, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('A', 'F', 8, 0, 8, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('B', 'M', 9, 0, 9, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('B', 'W', 9, 0, 9, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('B', 'F', 9, 0, 9, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('C', 'M', 11, 0, 11, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('C', 'W', 11, 0, 11, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('C', 'F', 11, 0, 11, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('D', 'M', 13, 0, 13, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('D', 'W', 13, 0, 13, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('D', 'F', 13, 0, 13, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('E', 'T', 10, 30, 11, 45);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('E', 'R', 10, 30, 11, 45);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('F', 'T', 14, 30, 15, 45);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('F', 'R', 14, 30, 15, 45);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('G', 'M', 16, 0, 16, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('G', 'W', 16, 0, 16, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('G', 'F', 16, 0, 16, 50);
INSERT INTO "time_slot" ("time_slot_id", "day", "start_hr", "start_min", "end_hr", "end_min") VALUES ('H', 'W', 10, 0, 12, 30);
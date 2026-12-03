PRAGMA foreign_keys=OFF;
CREATE TABLE all_star (
    player_id TEXT,
    year INTEGER,
    game_num INTEGER,
    game_id TEXT,
    team_id TEXT,
    league_id TEXT,
    gp NUMERIC,
    starting_pos NUMERIC,
    foreign key (player_id) references player(player_id)
);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('gomezle01', 1933, 0, 'ALS193307060', 'NYA', 'AL', 1, 1);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('ferreri01', 1933, 0, 'ALS193307060', 'BOS', 'AL', 1, 2);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('gehrilo01', 1933, 0, 'ALS193307060', 'NYA', 'AL', 1, 3);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('gehrich01', 1933, 0, 'ALS193307060', 'DET', 'AL', 1, 4);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('dykesji01', 1933, 0, 'ALS193307060', 'CHA', 'AL', 1, 5);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('cronijo01', 1933, 0, 'ALS193307060', 'WS1', 'AL', 1, 6);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('chapmbe01', 1933, 0, 'ALS193307060', 'NYA', 'AL', 1, 7);
INSERT INTO "all_star" ("player_id", "year", "game_num", "game_id", "team_id", "league_id", "gp", "starting_pos") VALUES ('simmoal01', 1933, 0, 'ALS193307060', 'CHA', 'AL', 1, 8);
CREATE TABLE appearances (
    year INTEGER,
    team_id TEXT,
    league_id TEXT,
    player_id TEXT,
    g_all NUMERIC,
    gs NUMERIC,
    g_batting INTEGER,
    g_defense NUMERIC,
    g_p INTEGER,
    g_c INTEGER,
    g_1b INTEGER,
    g_2b INTEGER,
    g_3b INTEGER,
    g_ss INTEGER,
    g_lf INTEGER,
    g_cf INTEGER,
    g_rf INTEGER,
    g_of INTEGER,
    g_dh NUMERIC,
    g_ph NUMERIC,
    g_pr NUMERIC,
    foreign key (team_id) references team(team_id),
    foreign key (player_id) references player(player_id)
);
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'barnero01', 31, '', 31, 31, 0, 0, 0, 16, 0, 15, 0, 0, 0, 0, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'barrofr01', 18, '', 18, 18, 0, 0, 0, 1, 0, 0, 13, 0, 4, 17, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'birdsda01', 29, '', 29, 29, 0, 7, 0, 0, 0, 0, 0, 0, 27, 27, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'conefr01', 19, '', 19, 19, 0, 0, 0, 0, 0, 0, 18, 0, 1, 18, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'gouldch01', 31, '', 31, 31, 0, 0, 30, 0, 0, 0, 0, 0, 1, 1, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'jackssa01', 16, '', 16, 16, 0, 0, 0, 14, 0, 1, 0, 1, 0, 1, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'mcveyca01', 29, '', 29, 29, 0, 29, 0, 0, 1, 0, 0, 0, 5, 5, '', '', '');
INSERT INTO "appearances" ("year", "team_id", "league_id", "player_id", "g_all", "gs", "g_batting", "g_defense", "g_p", "g_c", "g_1b", "g_2b", "g_3b", "g_ss", "g_lf", "g_cf", "g_rf", "g_of", "g_dh", "g_ph", "g_pr") VALUES (1871, 'BS1', '', 'schafha01', 31, '', 31, 31, 0, 0, 0, 0, 31, 0, 0, 0, 0, 0, '', '', '');
CREATE TABLE batting ( player_id TEXT, year INTEGER, stint INTEGER, team_id TEXT, league_id TEXT, g INTEGER, ab NUMERIC,
    r NUMERIC,
    h NUMERIC,
    double NUMERIC,
    triple NUMERIC,
    hr NUMERIC,
    rbi NUMERIC,
    sb NUMERIC,
    cs NUMERIC,
    bb NUMERIC,
    so NUMERIC,
    ibb NUMERIC,
    hbp NUMERIC,
    sh NUMERIC,
    sf NUMERIC,
    g_idp NUMERIC,
foreign key (player_id) references player(player_id)
);
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('abercda01', 1871, 1, 'TRO', '', 1, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('addybo01', 1871, 1, 'RC1', '', 25, 118, 30, 32, 6, 0, 0, 13, 8, 1, 4, 0, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('allisar01', 1871, 1, 'CL1', '', 29, 137, 28, 40, 4, 5, 0, 19, 3, 1, 2, 5, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('allisdo01', 1871, 1, 'WS3', '', 27, 133, 28, 44, 10, 2, 2, 27, 1, 1, 0, 2, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('ansonca01', 1871, 1, 'RC1', '', 25, 120, 29, 39, 11, 3, 0, 16, 6, 2, 2, 1, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('armstbo01', 1871, 1, 'FW1', '', 12, 49, 9, 11, 2, 1, 0, 5, 0, 1, 0, 1, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('barkeal01', 1871, 1, 'RC1', '', 1, 4, 0, 1, 0, 0, 0, 2, 0, 0, 1, 0, '', '', '', '', '');
INSERT INTO "batting" ("player_id", "year", "stint", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES ('barnero01', 1871, 1, 'BS1', '', 31, 157, 66, 63, 10, 9, 0, 34, 11, 6, 13, 1, '', '', '', '', '');
CREATE TABLE batting_postseason (
    year INTEGER,
    round TEXT,
    player_id TEXT,
    team_id TEXT,
    league_id TEXT,
    g INTEGER,
    ab INTEGER,
    r INTEGER,
    h INTEGER,
    double INTEGER,
    triple INTEGER,
    hr INTEGER,
    rbi INTEGER,
    sb INTEGER,
    cs NUMERIC,
    bb INTEGER,
    so INTEGER,
    ibb NUMERIC,
    hbp NUMERIC,
    sh NUMERIC,
    sf NUMERIC,
    g_idp NUMERIC,
	foreign key (player_id) references player(player_id),
	foreign key (team_id) references team(team_id)
);
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'becanbu01', 'NY4', 'AA', 1, 2, 0, 1, 0, 0, 0, 0, 0, '', 0, 0, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'bradyst01', 'NY4', 'AA', 3, 10, 1, 0, 0, 0, 0, 0, 0, '', 0, 1, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'esterdu01', 'NY4', 'AA', 3, 10, 0, 3, 1, 0, 0, 0, 1, '', 0, 3, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'forstto01', 'NY4', 'AA', 1, 3, 0, 0, 0, 0, 0, 0, 0, '', 0, 1, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'keefeti01', 'NY4', 'AA', 2, 5, 0, 1, 0, 0, 0, 0, 0, '', 0, 4, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'kenneed01', 'NY4', 'AA', 3, 7, 0, 0, 0, 0, 0, 0, 0, '', 0, 2, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'nelsoca01', 'NY4', 'AA', 3, 10, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, 0, '', '', '', '');
INSERT INTO "batting_postseason" ("year", "round", "player_id", "team_id", "league_id", "g", "ab", "r", "h", "double", "triple", "hr", "rbi", "sb", "cs", "bb", "so", "ibb", "hbp", "sh", "sf", "g_idp") VALUES (1884, 'WS', 'orrda01', 'NY4', 'AA', 3, 9, 0, 1, 0, 0, 0, 0, 0, '', 0, 0, 0, '', '', '', '');
CREATE TABLE college (
    college_id TEXT,
    name_full TEXT,
    city TEXT,
    state TEXT,
    country TEXT);
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('abilchrist', 'Abilene Christian University', 'Abilene', 'TX', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('adelphi', 'Adelphi University', 'Garden City', 'NY', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('adrianmi', 'Adrian College', 'Adrian', 'MI', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('akron', 'University of Akron', 'Akron', 'OH', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('alabama', 'University of Alabama', 'Tuscaloosa', 'AL', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('alabamaam', 'Alabama A&M University', 'Normal', 'AL', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('alabamast', 'Alabama State University', 'Montgomery', 'AL', 'USA');
INSERT INTO "college" ("college_id", "name_full", "city", "state", "country") VALUES ('albanyst', 'Albany State University', 'Albany', 'GA', 'USA');
CREATE TABLE fielding (
    player_id TEXT,
    year INTEGER,
    stint INTEGER,
    team_id TEXT,
    league_id TEXT,
    pos TEXT,
    g INTEGER,
    gs NUMERIC,
    inn_outs NUMERIC,
    po NUMERIC,
    a NUMERIC,
    e NUMERIC,
    dp NUMERIC,
    pb NUMERIC,
    wp NUMERIC,
    sb NUMERIC,
    cs NUMERIC,
    zr NUMERIC,
	foreign key (player_id) references player(player_id)
);
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('abercda01', 1871, 1, 'TRO', '', 'SS', 1, '', '', 1, 3, 2, 0, '', '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('addybo01', 1871, 1, 'RC1', '', '2B', 22, '', '', 67, 72, 42, 5, '', '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('addybo01', 1871, 1, 'RC1', '', 'SS', 3, '', '', 8, 14, 7, 0, '', '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('allisar01', 1871, 1, 'CL1', '', '2B', 2, '', '', 1, 4, 0, 0, '', '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('allisar01', 1871, 1, 'CL1', '', 'OF', 29, '', '', 51, 3, 7, 1, '', '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('allisdo01', 1871, 1, 'WS3', '', 'C', 27, '', '', 68, 15, 20, 4, 0, '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('ansonca01', 1871, 1, 'RC1', '', '1B', 1, '', '', 7, 0, 0, 0, '', '', '', '', '');
INSERT INTO "fielding" ("player_id", "year", "stint", "team_id", "league_id", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "pb", "wp", "sb", "cs", "zr") VALUES ('ansonca01', 1871, 1, 'RC1', '', '2B', 2, '', '', 3, 4, 1, 0, '', '', '', '', '');
CREATE TABLE fielding_outfield (
    player_id TEXT,
    year INTEGER,
    stint INTEGER,
    glf NUMERIC,
    gcf NUMERIC,
    grf NUMERIC,
	foreign key (player_id) references player(player_id)
);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('allisar01', 1871, 1, 0, 29, 0);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('ansonca01', 1871, 1, 1, 0, 0);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('armstbo01', 1871, 1, 0, 11, 1);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('barkeal01', 1871, 1, 1, 0, 0);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('barrofr01', 1871, 1, 13, 0, 4);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('battijo01', 1871, 1, 0, 0, 1);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('bealsto01', 1871, 1, 4, 0, 4);
INSERT INTO "fielding_outfield" ("player_id", "year", "stint", "glf", "gcf", "grf") VALUES ('bechtge01', 1871, 1, 1, 3, 11);
CREATE TABLE fielding_postseason (
    player_id TEXT,
    year INTEGER,
    team_id TEXT,
    league_id TEXT,
    round TEXT,
    pos TEXT,
    g INTEGER,
    gs NUMERIC,
    inn_outs NUMERIC,
    po INTEGER,
    a INTEGER,
    e INTEGER,
    dp INTEGER,
    tp INTEGER,
    pb NUMERIC,
    sb NUMERIC,
    cs NUMERIC,
	foreign key (player_id) references player(player_id),
	foreign key (team_id) references player(team_id)
);
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('colliji01', 1903, 'BOS', 'AL', 'WS', '3B', 8, 8, 213, 9, 18, 1, 1, 0, '', '', '');
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('crigelo01', 1903, 'BOS', 'AL', 'WS', 'C', 8, 8, 213, 54, 7, 3, 2, 0, 0, 9, 3);
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('dinnebi01', 1903, 'BOS', 'AL', 'WS', 'P', 4, 4, 105, 2, 9, 0, 0, 0, '', 6, 1);
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('doughpa01', 1903, 'BOS', 'AL', 'WS', 'LF', 8, 8, 213, 13, 3, 1, 1, 0, '', '', '');
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('ferriho01', 1903, 'BOS', 'AL', 'WS', '2B', 8, 8, 213, 18, 23, 2, 2, 0, '', '', '');
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('freembu01', 1903, 'BOS', 'AL', 'WS', 'RF', 8, 8, 213, 10, 0, 0, 0, 0, '', '', '');
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('hugheto01', 1903, 'BOS', 'AL', 'WS', 'P', 1, 1, 6, 0, 0, 0, 0, 0, '', 0, 0);
INSERT INTO "fielding_postseason" ("player_id", "year", "team_id", "league_id", "round", "pos", "g", "gs", "inn_outs", "po", "a", "e", "dp", "tp", "pb", "sb", "cs") VALUES ('lachaca01', 1903, 'BOS', 'AL', 'WS', '1B', 8, 8, 213, 77, 3, 3, 3, 0, '', '', '');
CREATE TABLE hall_of_fame (
    player_id TEXT,
    yearid INTEGER,
    votedby TEXT,
    ballots NUMERIC,
    needed NUMERIC,
    votes NUMERIC,
    inducted TEXT,
    category TEXT,
    needed_note TEXT,
	foreign key (player_id) references player(player_id)
);
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('cobbty01', 1936, 'BBWAA', 226, 170, 222, 'Y', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('ruthba01', 1936, 'BBWAA', 226, 170, 215, 'Y', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('wagneho01', 1936, 'BBWAA', 226, 170, 215, 'Y', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('mathech01', 1936, 'BBWAA', 226, 170, 205, 'Y', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('johnswa01', 1936, 'BBWAA', 226, 170, 189, 'Y', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('lajoina01', 1936, 'BBWAA', 226, 170, 146, 'N', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('speaktr01', 1936, 'BBWAA', 226, 170, 133, 'N', 'Player', '');
INSERT INTO "hall_of_fame" ("player_id", "yearid", "votedby", "ballots", "needed", "votes", "inducted", "category", "needed_note") VALUES ('youngcy01', 1936, 'BBWAA', 226, 170, 111, 'N', 'Player', '');
CREATE TABLE home_game (
    year INTEGER,
    league_id TEXT,
    team_id TEXT,
    park_id TEXT,
    span_first TEXT,
    span_last TEXT,
    games INTEGER,
    openings INTEGER,
    attendance INTEGER,
	foreign key (team_id) references team(team_id),
	foreign key (park_id) references park(park_id)
);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'BS1', 'BOS01', '1871-05-16', '1871-10-07', 16, 16, 32600);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'BS1', 'NYC01', '1871-05-27', '1871-05-27', 1, 1, 3000);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'CH1', 'CHI01', '1871-05-08', '1871-09-29', 16, 15, 85500);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'CH1', 'NYC01', '1871-10-30', '1871-10-30', 1, 1, 600);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'CL1', 'CIN01', '1871-05-13', '1871-07-22', 2, 2, 2200);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'CL1', 'CLE01', '1871-05-11', '1871-09-27', 11, 6, 9500);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'FW1', 'FOR01', '1871-05-04', '1871-08-29', 9, 4, 2350);
INSERT INTO "home_game" ("year", "league_id", "team_id", "park_id", "span_first", "span_last", "games", "openings", "attendance") VALUES (1871, '', 'NY2', 'NYC01', '1871-05-25', '1871-09-22', 19, 18, 42050);
CREATE TABLE manager (
    player_id TEXT,
    year INTEGER,
    team_id TEXT,
    league_id TEXT,
    inseason INTEGER,
    g INTEGER,
    w INTEGER,
    l INTEGER,
    rank NUMERIC,
    plyr_mgr TEXT,
	foreign key (team_id) references team(team_id)
);
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('wrighha01', 1871, 'BS1', '', 1, 31, 20, 10, 3, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('woodji01', 1871, 'CH1', '', 1, 28, 19, 9, 2, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('paborch01', 1871, 'CL1', '', 1, 29, 10, 19, 8, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('lennobi01', 1871, 'FW1', '', 1, 14, 5, 9, 8, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('deaneha01', 1871, 'FW1', '', 2, 5, 2, 3, 8, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('fergubo01', 1871, 'NY2', '', 1, 33, 16, 17, 5, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('mcbridi01', 1871, 'PH1', '', 1, 28, 21, 7, 1, 'Y');
INSERT INTO "manager" ("player_id", "year", "team_id", "league_id", "inseason", "g", "w", "l", "rank", "plyr_mgr") VALUES ('hastisc01', 1871, 'RC1', '', 1, 25, 4, 21, 9, 'Y');
CREATE TABLE manager_award (
    player_id TEXT,
    award_id TEXT,
    year INTEGER,
    league_id TEXT,
    tie TEXT,
    notes NUMERIC,
    foreign key (player_id) references player(player_id)
);
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('larusto01', 'BBWAA Manager of the year', 1983, 'AL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('lasorto01', 'BBWAA Manager of the year', 1983, 'NL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('andersp01', 'BBWAA Manager of the year', 1984, 'AL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('freyji99', 'BBWAA Manager of the year', 1984, 'NL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('coxbo01', 'BBWAA Manager of the year', 1985, 'AL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('herzowh01', 'BBWAA Manager of the year', 1985, 'NL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('mcnamjo99', 'BBWAA Manager of the year', 1986, 'AL', '', '');
INSERT INTO "manager_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('lanieha01', 'BBWAA Manager of the year', 1986, 'NL', '', '');
CREATE TABLE manager_award_vote (
    award_id TEXT,
    year INTEGER,
    league_id TEXT,
    player_id TEXT,
    points_won INTEGER,
    points_max INTEGER,
    votes_first INTEGER);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'AL', 'altobjo01', 7, 28, 7);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'AL', 'coxbo01', 4, 28, 4);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'AL', 'larusto01', 17, 28, 17);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'NL', 'lasorto01', 10, 24, 10);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'NL', 'lillibo01', 9, 24, 9);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'NL', 'owenspa99', 1, 24, 1);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1983, 'NL', 'tannech01', 4, 24, 4);
INSERT INTO "manager_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Mgr of the year', 1984, 'AL', 'andersp01', 96, 140, 13);
CREATE TABLE manager_half (
    player_id TEXT,
    year INTEGER,
    team_id TEXT,
    league_id TEXT,
    inseason INTEGER,
    half INTEGER,
    g INTEGER,
    w INTEGER,
    l INTEGER,
    rank INTEGER,
	foreign key (team_id) references team(team_id)
);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('hanlone01', 1892, 'BLN', 'NL', 3, 1, 56, 17, 39, 12);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('hanlone01', 1892, 'BLN', 'NL', 3, 2, 77, 26, 46, 10);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('vanhage01', 1892, 'BLN', 'NL', 1, 1, 11, 1, 10, 12);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('waltzjo99', 1892, 'BLN', 'NL', 2, 1, 8, 2, 6, 12);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('wardjo01', 1892, 'BRO', 'NL', 1, 1, 78, 51, 26, 2);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('wardjo01', 1892, 'BRO', 'NL', 1, 2, 80, 44, 33, 3);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('seleefr99', 1892, 'BSN', 'NL', 1, 1, 75, 52, 22, 1);
INSERT INTO "manager_half" ("player_id", "year", "team_id", "league_id", "inseason", "half", "g", "w", "l", "rank") VALUES ('seleefr99', 1892, 'BSN', 'NL', 1, 2, 77, 50, 26, 2);
CREATE TABLE park (
    park_id TEXT,
    park_name TEXT,
    park_alias TEXT,
    city TEXT,
    state TEXT,
    country TEXT);
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ALB01', 'Riverside Park', '', 'Albany', 'NY', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ALT01', 'Columbia Park', '', 'Altoona', 'PA', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ANA01', 'Angel Stadium of Anaheim', 'Edison Field; Anaheim Stadium', 'Anaheim', 'CA', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ARL01', 'Arlington Stadium', '', 'Arlington', 'TX', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ARL02', 'Rangers Ballpark in Arlington', 'The Ballpark in Arlington; Ameriquest Field', 'Arlington', 'TX', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ATL01', 'Atlanta-Fulton County Stadium', '', 'Atlanta', 'GA', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('ATL02', 'Turner Field', '', 'Atlanta', 'GA', 'US');
INSERT INTO "park" ("park_id", "park_name", "park_alias", "city", "state", "country") VALUES ('BAL01', 'Madison Avenue Grounds', '', 'Baltimore', 'MD', 'US');
CREATE TABLE pitching (
    player_id TEXT,
    year INTEGER,
    stint INTEGER,
    team_id TEXT,
    league_id TEXT,
    w INTEGER,
    l INTEGER,
    g INTEGER,
    gs INTEGER,
    cg INTEGER,
    sho INTEGER,
    sv INTEGER,
    ipouts NUMERIC,
    h INTEGER,
    er INTEGER,
    hr INTEGER,
    bb INTEGER,
    so INTEGER,
    baopp NUMERIC,
    era NUMERIC,
    ibb NUMERIC,
    wp NUMERIC,
    hbp NUMERIC,
    bk INTEGER,
    bfp NUMERIC,
    gf NUMERIC,
    r INTEGER,
    sh NUMERIC,
    sf NUMERIC,
    g_idp NUMERIC);
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('bechtge01', 1871, 1, 'PH1', '', 1, 2, 3, 3, 2, 0, 0, 78, 43, 23, 0, 11, 1, '', 7.96, '', '', '', 0, '', '', 42, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('brainas01', 1871, 1, 'WS3', '', 12, 15, 30, 30, 30, 0, 0, 792, 361, 132, 4, 37, 13, '', 4.5, '', '', '', 0, '', '', 292, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('fergubo01', 1871, 1, 'NY2', '', 0, 0, 1, 0, 0, 0, 0, 3, 8, 3, 0, 0, 0, '', 27, '', '', '', 0, '', '', 9, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('fishech01', 1871, 1, 'RC1', '', 4, 16, 24, 24, 22, 1, 0, 639, 295, 103, 3, 31, 15, '', 4.35, '', '', '', 0, '', '', 257, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('fleetfr01', 1871, 1, 'NY2', '', 0, 1, 1, 1, 1, 0, 0, 27, 20, 10, 0, 3, 0, '', 10, '', '', '', 0, '', '', 21, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('flowedi01', 1871, 1, 'TRO', '', 0, 0, 1, 0, 0, 0, 0, 3, 1, 0, 0, 0, 0, '', 0, '', '', '', 0, '', '', 0, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('mackde01', 1871, 1, 'RC1', '', 0, 1, 3, 1, 1, 0, 0, 39, 20, 5, 0, 3, 1, '', 3.46, '', '', '', 0, '', '', 30, '', '', '');
INSERT INTO "pitching" ("player_id", "year", "stint", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('mathebo01', 1871, 1, 'FW1', '', 6, 11, 19, 19, 19, 1, 0, 507, 261, 97, 5, 21, 17, '', 5.17, '', '', '', 2, '', '', 243, '', '', '');
CREATE TABLE pitching_postseason (
    player_id TEXT,
    year INTEGER,
    round TEXT,
    team_id TEXT,
    league_id TEXT,
    w INTEGER,
    l INTEGER,
    g INTEGER,
    gs INTEGER,
    cg INTEGER,
    sho INTEGER,
    sv INTEGER,
    ipouts INTEGER,
    h INTEGER,
    er INTEGER,
    hr INTEGER,
    bb INTEGER,
    so INTEGER,
    baopp TEXT,
    era NUMERIC,
    ibb NUMERIC,
    wp NUMERIC,
    hbp NUMERIC,
    bk NUMERIC,
    bfp NUMERIC,
    gf INTEGER,
    r INTEGER,
    sh NUMERIC,
    sf NUMERIC,
    g_idp NUMERIC);
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('becanbu01', 1884, 'WS', 'NY4', 'AA', 0, 1, 1, 1, 1, 0, 0, 18, 9, 7, 0, 2, 1, '', 10.5, '', '', '', '', '', 0, 12, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('keefeti01', 1884, 'WS', 'NY4', 'AA', 0, 2, 2, 2, 2, 0, 0, 45, 10, 6, 1, 3, 12, '', 3.6, '', '', '', '', '', 0, 9, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('radboch01', 1884, 'WS', 'PRO', 'NL', 3, 0, 3, 3, 3, 1, 0, 66, 11, 0, 0, 0, 17, '', 0, '', '', '', '', '', 0, 3, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('clarkjo01', 1885, 'WS', 'CHN', 'NL', 0, 1, 2, 2, 2, 0, 0, 48, 15, 2, 0, 1, 15, '', 1.13, '', '', '', '', '', 0, 14, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('mccorji01', 1885, 'WS', 'CHN', 'NL', 3, 2, 5, 5, 5, 0, 0, 108, 27, 8, 0, 6, 19, '', 2, '', '', '', '', '', 0, 22, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('carutbo01', 1885, 'WS', 'SL4', 'AA', 1, 1, 3, 3, 3, 0, 0, 78, 25, 7, 1, 4, 16, '', 2.42, '', '', '', '', '', 0, 18, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('foutzda01', 1885, 'WS', 'SL4', 'AA', 2, 2, 4, 4, 4, 0, 0, 87, 30, 2, 1, 9, 14, '', 0.62, '', '', '', '', '', 0, 20, '', '', '');
INSERT INTO "pitching_postseason" ("player_id", "year", "round", "team_id", "league_id", "w", "l", "g", "gs", "cg", "sho", "sv", "ipouts", "h", "er", "hr", "bb", "so", "baopp", "era", "ibb", "wp", "hbp", "bk", "bfp", "gf", "r", "sh", "sf", "g_idp") VALUES ('clarkjo01', 1886, 'WS', 'CHN', 'NL', 2, 2, 4, 4, 3, 1, 0, 93, 25, 7, 0, 12, 28, '', 2.03, '', '', '', '', '', 0, 15, '', '', '');
CREATE TABLE player (
    player_id TEXT,
    birth_year NUMERIC,
    birth_month NUMERIC,
    birth_day NUMERIC,
    birth_country TEXT,
    birth_state TEXT,
    birth_city TEXT,
    death_year NUMERIC,
    death_month NUMERIC,
    death_day NUMERIC,
    death_country TEXT,
    death_state TEXT,
    death_city TEXT,
    name_first TEXT,
    name_last TEXT,
    name_given TEXT,
    weight NUMERIC,
    height NUMERIC,
    bats TEXT,
    throws TEXT,
    debut TEXT,
    final_game TEXT,
    retro_id TEXT,
    bbref_id TEXT);
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('aardsda01', 1981, 12, 27, 'USA', 'CO', 'Denver', '', '', '', '', '', '', 'David', 'Aardsma', 'David Allan', 220, 75, 'R', 'R', '2004-04-06', '2015-08-23', 'aardd001', 'aardsda01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('aaronha01', 1934, 2, 5, 'USA', 'AL', 'Mobile', '', '', '', '', '', '', 'Hank', 'Aaron', 'Henry Louis', 180, 72, 'R', 'R', '1954-04-13', '1976-10-03', 'aaroh101', 'aaronha01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('aaronto01', 1939, 8, 5, 'USA', 'AL', 'Mobile', 1984, 8, 16, 'USA', 'GA', 'Atlanta', 'Tommie', 'Aaron', 'Tommie Lee', 190, 75, 'R', 'R', '1962-04-10', '1971-09-26', 'aarot101', 'aaronto01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('aasedo01', 1954, 9, 8, 'USA', 'CA', 'Orange', '', '', '', '', '', '', 'Don', 'Aase', 'Donald William', 190, 75, 'R', 'R', '1977-07-26', '1990-10-03', 'aased001', 'aasedo01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('abadan01', 1972, 8, 25, 'USA', 'FL', 'Palm Beach', '', '', '', '', '', '', 'Andy', 'Abad', 'Fausto Andres', 184, 73, 'L', 'L', '2001-09-10', '2006-04-13', 'abada001', 'abadan01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('abadfe01', 1985, 12, 17, 'D.R.', 'La Romana', 'La Romana', '', '', '', '', '', '', 'Fernando', 'Abad', 'Fernando Antonio', 220, 73, 'L', 'L', '2010-07-28', '2015-10-03', 'abadf001', 'abadfe01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('abadijo01', 1854, 11, 4, 'USA', 'PA', 'Philadelphia', 1905, 5, 17, 'USA', 'NJ', 'Pemberton', 'John', 'Abadie', 'John W.', 192, 72, 'R', 'R', '1875-04-26', '1875-06-10', 'abadj101', 'abadijo01');
INSERT INTO "player" ("player_id", "birth_year", "birth_month", "birth_day", "birth_country", "birth_state", "birth_city", "death_year", "death_month", "death_day", "death_country", "death_state", "death_city", "name_first", "name_last", "name_given", "weight", "height", "bats", "throws", "debut", "final_game", "retro_id", "bbref_id") VALUES ('abbated01', 1877, 4, 15, 'USA', 'PA', 'Latrobe', 1957, 1, 6, 'USA', 'FL', 'Fort Lauderdale', 'Ed', 'Abbaticchio', 'Edward James', 170, 71, 'R', 'R', '1897-09-04', '1910-09-15', 'abbae101', 'abbated01');
CREATE TABLE player_award ( 
	player_id TEXT, 
	award_id TEXT, 
	year INTEGER, 
	league_id TEXT,
    	tie TEXT,
    	notes TEXT,
	foreign key (player_id) references player(player_id)
);
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('bondto01', 'Pitching Triple Crown', 1877, 'NL', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('hinespa01', 'Triple Crown', 1878, 'NL', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('heckegu01', 'Pitching Triple Crown', 1884, 'AA', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('radboch01', 'Pitching Triple Crown', 1884, 'NL', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('oneilti01', 'Triple Crown', 1887, 'AA', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('keefeti01', 'Pitching Triple Crown', 1888, 'NL', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('clarkjo01', 'Pitching Triple Crown', 1889, 'NL', '', '');
INSERT INTO "player_award" ("player_id", "award_id", "year", "league_id", "tie", "notes") VALUES ('rusieam01', 'Pitching Triple Crown', 1894, 'NL', '', '');
CREATE TABLE player_award_vote (
    award_id TEXT,
    year INTEGER,
    league_id TEXT,
    player_id TEXT,
    points_won NUMERIC,
    points_max INTEGER,
    votes_first NUMERIC,
   foreign key (player_id) references player(player_id)
);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1956, 'ML', 'fordwh01', 1, 16, 1);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1956, 'ML', 'maglisa01', 4, 16, 4);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1956, 'ML', 'newcodo01', 10, 16, 10);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1956, 'ML', 'spahnwa01', 1, 16, 1);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1957, 'ML', 'donovdi01', 1, 16, 1);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1957, 'ML', 'spahnwa01', 15, 16, 15);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1958, 'ML', 'burdele01', 3, 16, 3);
INSERT INTO "player_award_vote" ("award_id", "year", "league_id", "player_id", "points_won", "points_max", "votes_first") VALUES ('Cy Young', 1958, 'ML', 'frienbo01', 3, 16, 3);
CREATE TABLE player_college ( player_id TEXT,
    college_id TEXT,
    year INTEGER,
	foreign key (player_id) references player(player_id),
	foreign key (college_id) references college(college_id)
);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('aardsda01', 'pennst', 2001);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('aardsda01', 'rice', 2002);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('aardsda01', 'rice', 2003);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('abadan01', 'gamiddl', 1992);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('abadan01', 'gamiddl', 1993);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('abbeybe01', 'vermont', 1889);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('abbeybe01', 'vermont', 1890);
INSERT INTO "player_college" ("player_id", "college_id", "year") VALUES ('abbeybe01', 'vermont', 1891);
CREATE TABLE postseason (
    year INTEGER,
    round TEXT,
    team_id_winner TEXT,
    league_id_winner TEXT,
    team_id_loser TEXT,
    league_id_loser TEXT,
    wins INTEGER,
    losses INTEGER,
    ties INTEGER);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1884, 'WS', 'PRO', 'NL', 'NYP', 'AA', 3, 0, 0);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1885, 'WS', 'CHC', 'NL', 'STL', 'AA', 3, 3, 1);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1886, 'WS', 'STL', 'AA', 'CHC', 'NL', 4, 2, 0);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1887, 'WS', 'DTN', 'NL', 'STL', 'AA', 10, 5, 0);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1888, 'WS', 'NYG', 'NL', 'STL', 'AA', 6, 4, 0);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1889, 'WS', 'NYG', 'NL', 'BRO', 'AA', 6, 3, 0);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1890, 'WS', 'BRO', 'NL', 'LOU', 'AA', 3, 3, 1);
INSERT INTO "postseason" ("year", "round", "team_id_winner", "league_id_winner", "team_id_loser", "league_id_loser", "wins", "losses", "ties") VALUES (1892, 'CS', 'BSN', 'NL', 'CLV', 'NL', 5, 0, 1);
CREATE TABLE salary (
    year INTEGER,
    team_id TEXT,
    league_id TEXT,
    player_id TEXT,
    salary INTEGER);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'barkele01', 870000);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'bedrost01', 550000);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'benedbr01', 545000);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'campri01', 633333);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'ceronri01', 625000);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'chambch01', 800000);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'dedmoje01', 150000);
INSERT INTO "salary" ("year", "team_id", "league_id", "player_id", "salary") VALUES (1985, 'ATL', 'NL', 'forstte01', 483333);
CREATE TABLE team (
    year INTEGER,
    league_id TEXT,
    team_id TEXT,
    franchise_id TEXT,
    div_id TEXT,
    rank INTEGER,
    g INTEGER,
    ghome NUMERIC,
    w INTEGER,
    l INTEGER,
    div_win TEXT,
    wc_win TEXT,
    lg_win TEXT,
    ws_win TEXT,
    r INTEGER,
    ab INTEGER,
    h INTEGER,
    double INTEGER,
    triple INTEGER,
    hr INTEGER,
    bb INTEGER,
    so NUMERIC,
    sb NUMERIC,
    cs NUMERIC,
    hbp NUMERIC,
    sf NUMERIC,
    ra INTEGER,
    er INTEGER,
    era NUMERIC,
    cg INTEGER,
    sho INTEGER,
    sv INTEGER,
    ipouts INTEGER,
    ha INTEGER,
    hra INTEGER,
    bba INTEGER,
    soa INTEGER,
    e INTEGER,
    dp NUMERIC,
    fp NUMERIC,
    name TEXT,
    park TEXT,
    attendance NUMERIC,
    bpf INTEGER,
    ppf INTEGER,
    team_id_br TEXT,
    team_id_lahman45 TEXT,
    team_id_retro TEXT);
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'BS1', 'BNA', '', 3, 31, '', 20, 10, '', '', 'N', '', 401, 1372, 426, 70, 37, 3, 60, 19, 73, '', '', '', 303, 109, 3.55, 22, 1, 3, 828, 367, 2, 42, 23, 225, '', 0.83, 'Boston Red Stockings', 'South End Grounds I', '', 103, 98, 'BOS', 'BS1', 'BS1');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'CH1', 'CNA', '', 2, 28, '', 19, 9, '', '', 'N', '', 302, 1196, 323, 52, 21, 10, 60, 22, 69, '', '', '', 241, 77, 2.76, 25, 0, 1, 753, 308, 6, 28, 22, 218, '', 0.82, 'Chicago White Stockings', 'Union Base-Ball Grounds', '', 104, 102, 'CHI', 'CH1', 'CH1');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'CL1', 'CFC', '', 8, 29, '', 10, 19, '', '', 'N', '', 249, 1186, 328, 35, 40, 7, 26, 25, 18, '', '', '', 341, 116, 4.11, 23, 0, 0, 762, 346, 13, 53, 34, 223, '', 0.81, 'Cleveland Forest Citys', 'National Association Grounds', '', 96, 100, 'CLE', 'CL1', 'CL1');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'FW1', 'KEK', '', 7, 19, '', 7, 12, '', '', 'N', '', 137, 746, 178, 19, 8, 2, 33, 9, 16, '', '', '', 243, 97, 5.17, 19, 1, 0, 507, 261, 5, 21, 17, 163, '', 0.8, 'Fort Wayne Kekiongas', 'Hamilton Field', '', 101, 107, 'KEK', 'FW1', 'FW1');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'NY2', 'NNA', '', 5, 33, '', 16, 17, '', '', 'N', '', 302, 1404, 403, 43, 21, 1, 33, 15, 46, '', '', '', 313, 121, 3.72, 32, 1, 0, 879, 373, 7, 42, 22, 227, '', 0.83, 'New York Mutuals', 'Union Grounds (Brooklyn)', '', 90, 88, 'NYU', 'NY2', 'NY2');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'PH1', 'PNA', '', 1, 28, '', 21, 7, '', '', 'Y', '', 376, 1281, 410, 66, 27, 9, 46, 23, 56, '', '', '', 266, 137, 4.95, 27, 0, 0, 747, 329, 3, 53, 16, 194, '', 0.84, 'Philadelphia Athletics', 'Jefferson Street Grounds', '', 102, 98, 'ATH', 'PH1', 'PH1');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'RC1', 'ROK', '', 9, 25, '', 4, 21, '', '', 'N', '', 231, 1036, 274, 44, 25, 3, 38, 30, 53, '', '', '', 287, 108, 4.3, 23, 1, 0, 678, 315, 3, 34, 16, 220, '', 0.82, 'Rockford Forest Citys', 'Agricultural Society Fair Grounds', '', 97, 99, 'ROK', 'RC1', 'RC1');
INSERT INTO "team" ("year", "league_id", "team_id", "franchise_id", "div_id", "rank", "g", "ghome", "w", "l", "div_win", "wc_win", "lg_win", "ws_win", "r", "ab", "h", "double", "triple", "hr", "bb", "so", "sb", "cs", "hbp", "sf", "ra", "er", "era", "cg", "sho", "sv", "ipouts", "ha", "hra", "bba", "soa", "e", "dp", "fp", "name", "park", "attendance", "bpf", "ppf", "team_id_br", "team_id_lahman45", "team_id_retro") VALUES (1871, '', 'TRO', 'TRO', '', 6, 29, '', 13, 15, '', '', 'N', '', 351, 1248, 384, 51, 34, 6, 49, 19, 62, '', '', '', 362, 153, 5.51, 28, 0, 0, 750, 431, 4, 75, 12, 198, '', 0.84, 'Troy Haymakers', "Haymakers' Grounds", '', 101, 100, 'TRO', 'TRO', 'TRO');
CREATE TABLE team_franchise (
    franchise_id TEXT,
    franchise_name TEXT,
    active TEXT,
    na_assoc TEXT);
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('ALT', 'Altoona Mountain City', 'N', '');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('ANA', 'Los Angeles Angels of Anaheim', 'Y', '');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('ARI', 'Arizona Diamondbacks', 'Y', '');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('ATH', 'Philadelphia Athletics', 'N', 'PNA');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('ATL', 'Atlanta Braves', 'Y', 'BNA');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('BAL', 'Baltimore Orioles', 'Y', '');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('BFB', 'Buffalo Bisons', 'N', '');
INSERT INTO "team_franchise" ("franchise_id", "franchise_name", "active", "na_assoc") VALUES ('BFL', 'Buffalo Bisons', 'N', '');
CREATE TABLE team_half (
    year INTEGER,
    league_id TEXT,
    team_id TEXT,
    half INTEGER,
    div_id TEXT,
    div_win TEXT,
    rank INTEGER,
    g INTEGER,
    w INTEGER,
    l INTEGER);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'NL', 'ATL', 1, 'W', 'N', 4, 54, 25, 29);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'NL', 'ATL', 2, 'W', 'N', 5, 52, 25, 27);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'AL', 'BAL', 1, 'E', 'N', 2, 54, 31, 23);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'AL', 'BAL', 2, 'E', 'N', 4, 51, 28, 23);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'AL', 'BOS', 1, 'E', 'N', 5, 56, 30, 26);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'AL', 'BOS', 2, 'E', 'N', 2, 52, 29, 23);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'AL', 'CAL', 1, 'W', 'N', 4, 60, 31, 29);
INSERT INTO "team_half" ("year", "league_id", "team_id", "half", "div_id", "div_win", "rank", "g", "w", "l") VALUES (1981, 'AL', 'CAL', 2, 'W', 'N', 6, 50, 20, 30);
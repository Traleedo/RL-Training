PRAGMA foreign_keys=OFF;
CREATE TABLE ACCOUNTS (
    custid      BIGINT      NOT NULL PRIMARY KEY,
    name        VARCHAR(64) NOT NULL
);
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (1, 'Brown');
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (2, 'Wang');
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (3, "O'mahony");
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (4, 'Weeks');
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (5, 'Granger');
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (6, 'Porter');
INSERT INTO "ACCOUNTS" ("custid", "name") VALUES (7, 'Wesley');
CREATE TABLE CHECKING (
    custid      BIGINT      NOT NULL PRIMARY KEY,
    balance        FLOAT       NOT NULL,
    FOREIGN KEY (custid) REFERENCES ACCOUNTS (custid)
);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (1, 10000.0);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (2, 2000.0);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (3, 3000.0);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (4, 7000.0);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (5, 10000.0);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (6, 77.0);
INSERT INTO "CHECKING" ("custid", "balance") VALUES (7, 7.0);
CREATE TABLE SAVINGS (
    custid      BIGINT      NOT NULL PRIMARY KEY,
    balance        FLOAT       NOT NULL,
    FOREIGN KEY (custid) REFERENCES ACCOUNTS (custid)
);
INSERT INTO "SAVINGS" ("custid", "balance") VALUES (1, 200000.0);
INSERT INTO "SAVINGS" ("custid", "balance") VALUES (2, 999999999.0);
INSERT INTO "SAVINGS" ("custid", "balance") VALUES (3, 230000.0);
INSERT INTO "SAVINGS" ("custid", "balance") VALUES (4, 60.0);
INSERT INTO "SAVINGS" ("custid", "balance") VALUES (5, 80000.0);
INSERT INTO "SAVINGS" ("custid", "balance") VALUES (6, 240.0);
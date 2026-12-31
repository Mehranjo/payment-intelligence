CREATE TABLE probes(bank TEXT,hour_id INTEGER,failed_minutes INTEGER CHECK(failed_minutes BETWEEN 0 AND 60),PRIMARY KEY(bank,hour_id));
CREATE TABLE payments(id INTEGER PRIMARY KEY,bank TEXT,hour_id INTEGER,minute_id INTEGER,outcome TEXT CHECK(outcome IN ('paid','timeout','declined')),cents INTEGER,ms INTEGER);

DROP TABLE IF EXISTS Etape;
DROP TABLE IF EXISTS Lieu;
DROP TABLE IF EXISTS Transport;
DROP TABLE IF EXISTS Mission;
DROP TABLE IF EXISTS Agent;

CREATE TABLE Agent(
   id_agent COUNTER,
   nom_agent VARCHAR(50) NOT NULL,
   prenom_agent VARCHAR(50) NOT NULL,
   adresse_agent VARCHAR(50) NOT NULL,
   telephone_agent VARCHAR(50) NOT NULL,
   PRIMARY KEY(id_agent)
);

CREATE TABLE Mission(
    id_mission COUNTER,
    libelle_mission VARCHAR(50) NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    agent_id INT NOT NULL,
    PRIMARY KEY (id_mission),
    CONSTRAINT fk_agent_mission
        FOREIGN KEY (agent_id) REFERENCES Agent(id_agent)
);

CREATE TABLE Transport(
    id_transport COUNTER,
    nom_transport VARCHAR(50) NOT NULL,
    taux_co2_km DECIMAL(10,2) NOT NULL,
    PRIMARY KEY(id_transport)
);

CREATE TABLE Lieu(
    id_lieu COUNTER,
    nom_lieu VARCHAR(50) NOT NULL,
    PRIMARY KEY(id_lieu)
);

CREATE TABLE Etape(
    id_etape COUNTER,
    num_ordre INT NOT NULL,
    distance_km INT NOT NULL,
    transport_id INT NOT NULL,
    lieu_id INT NOT NULL,
    lieu_1_id INT NOT NULL,
    mission_id INT NOT NULL,
    PRIMARY KEY(id_etape),
    CONSTRAINT fk_transport_etape
        FOREIGN KEY(transport_id) REFERENCES Transport(id_transport),
    CONSTRAINT fk_lieu_etape
        FOREIGN KEY(lieu_id) REFERENCES Lieu(id_lieu),
    CONSTRAINT fk_lieu1_etape
        FOREIGN KEY(lieu_1_id) REFERENCES Lieu(id_lieu),
    CONSTRAINT fk_mission_etape
        FOREIGN KEY(mission_id) REFERENCES Mission(id_mission)
);

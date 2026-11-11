DROP TABLE IF EXISTS etape;
DROP TABLE IF EXISTS lieu;
DROP TABLE IF EXISTS transport;
DROP TABLE IF EXISTS mission;
DROP TABLE IF EXISTS agent;

CREATE TABLE agent (
   id_agent AUTO_INCREMENT,
   nom_agent VARCHAR(50) NOT NULL,
   prenom_agent VARCHAR(50) NOT NULL,
   adresse_agent VARCHAR(50) NOT NULL,
   telephone_agent VARCHAR(50) NOT NULL,
   PRIMARY KEY(id_agent)
);

CREATE TABLE mission (
    id_mission AUTO-INCREMENT,
    libelle_mission VARCHAR(50) NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    agent_id INT NOT NULL,
    PRIMARY KEY (id_mission),
    CONSTRAINT fk_agent_mission
        FOREIGN KEY (agent_id) REFERENCES Agent(id_agent)
);

CREATE TABLE transport (
    id_transport AUTO_INCREMENT,
    nom_transport VARCHAR(50) NOT NULL,
    taux_co2_km DECIMAL(10,2) NOT NULL,
    PRIMARY KEY(id_transport)
);

CREATE TABLE lieu (
    id_lieu AUTO_INCREMENT,
    nom_lieu VARCHAR(50) NOT NULL,
    PRIMARY KEY(id_lieu)
);

CREATE TABLE etape (
    id_etape AUTO_INCREMENT,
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

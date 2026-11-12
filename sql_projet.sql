DROP TABLE IF EXISTS etape;
DROP TABLE IF EXISTS lieu;
DROP TABLE IF EXISTS transport;
DROP TABLE IF EXISTS mission;
DROP TABLE IF EXISTS agent;

CREATE TABLE agent (
   id_agent INT AUTO_INCREMENT,
   nom_agent VARCHAR(50) NOT NULL,
   prenom_agent VARCHAR(50) NOT NULL,
   adresse_agent VARCHAR(50) NOT NULL,
   telephone_agent VARCHAR(50) NOT NULL,
   PRIMARY KEY(id_agent)
);

CREATE TABLE mission (
    id_mission INT AUTO_INCREMENT,
    libelle_mission VARCHAR(50) NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    agent_id INT NOT NULL,
    PRIMARY KEY (id_mission),
    CONSTRAINT fk_agent_mission
        FOREIGN KEY (agent_id) REFERENCES agent(id_agent)
);

CREATE TABLE transport (
    id_transport INT AUTO_INCREMENT,
    nom_transport VARCHAR(50) NOT NULL,
    taux_co2_km DECIMAL(10,2) NOT NULL,
    PRIMARY KEY(id_transport)
);

CREATE TABLE lieu (
    id_lieu INT AUTO_INCREMENT,
    nom_lieu VARCHAR(50) NOT NULL,
    PRIMARY KEY(id_lieu)
);

CREATE TABLE etape (
    id_etape INT AUTO_INCREMENT,
    num_ordre INT NOT NULL,
    distance_km INT NOT NULL,
    transport_id INT NOT NULL,
    lieu_id INT NOT NULL,
    lieu_1_id INT NOT NULL,
    mission_id INT NOT NULL,
    PRIMARY KEY(id_etape),
    CONSTRAINT fk_transport_etape
        FOREIGN KEY(transport_id) REFERENCES transport(id_transport),
    CONSTRAINT fk_lieu_etape
        FOREIGN KEY(lieu_id) REFERENCES lieu(id_lieu),
    CONSTRAINT fk_lieu1_etape
        FOREIGN KEY(lieu_1_id) REFERENCES lieu(id_lieu),
    CONSTRAINT fk_mission_etape
        FOREIGN KEY(mission_id) REFERENCES mission(id_mission)
);


INSERT INTO agent(id_agent, nom_agent, prenom_agent, adresse_agent, telephone_agent) VALUES
    (NULL, "Marx", "Pablo", "6 Rue Etienne Jodelle, 75018 Paris", "+33671010656"),
    (NULL, "Bonnot", "Louis", "15 Rue Lemercier, 75017 Paris", "+33765456913"),
    (NULL, "Avril", "Irène", "105 Rue Nollet, 75017 Paris", "+33710777099") ,
    (NULL, "Poulain", "Angela", "12 Rue Paul Bodin, 75017 Paris", "+33611376109"),
    (NULL, "Dushesne", "François-René", "7 Cité des Trois Bornes, 75011 Paris", "+33647516042"),
    (NULL, "Audibert", "Marianne", "16 Rue Lord Byron, 75008 Paris", "+33787476891"),
    (NULL, "Chauvet", "Justin", "15 Av. Beaucour, 75008 Paris", "+33738268335"),
    (NULL, "Vernet", "Sandie", "7 Rue Portalis, 75008 Paris", "+33726856065"),
    (NULL, "Dreyfus", "Muriel", "10 Rue Claude Pouillet, 75017 Paris", "+33639566017"),
    (NULL, "Blaise", "Pascal", "2 Imp. Marie Blanche, 75018 Paris", "+33772669800");


INSERT INTO transport (id_transport, nom_transport, taux_co2_km) VALUES
    (NULL, 'Voiture essence', 192.00),
    (NULL, 'Voiture diesel', 171.00),
    (NULL, 'Train', 5.00),
    (NULL, 'Avion', 255.00),
    (NULL, 'Bus', 80.00),
    (NULL, 'Metro', 3.00),
    (NULL, 'Velo', 0.00),
    (NULL, 'Marche', 0.00),
    (NULL, 'Voiture electrique', 20.00),
    (NULL, 'TGV', 2.00);


INSERT INTO lieu (id_lieu, nom_lieu) VALUES
    (NULL, 'Paris'),
    (NULL, 'Lyon'),
    (NULL, 'Marseille'),
    (NULL, 'Lille'),
    (NULL, 'Bordeaux'),
    (NULL, 'Toulouse'),
    (NULL, 'Nantes'),
    (NULL, 'Strasbourg'),
    (NULL, 'Nice'),
    (NULL, 'Montpellier');



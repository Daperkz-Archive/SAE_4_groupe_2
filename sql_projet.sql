DROP TABLE IF EXISTS etape;
DROP TABLE IF EXISTS lieu;
DROP TABLE IF EXISTS type_lieu;
DROP TABLE IF EXISTS transport;
DROP TABLE IF EXISTS mission;
DROP TABLE IF EXISTS agent;
DROP TABLE IF EXISTS ville;


CREATE TABLE ville(
    id_ville INT,
    libelle_ville VARCHAR(50) NOT NULL,
    code_postale DECIMAL(5,0) NOT NULL,
    PRIMARY KEY(id_ville)
);

CREATE TABLE agent (
    id_agent INT AUTO_INCREMENT,
    nom_agent VARCHAR(50) NOT NULL,
    prenom_agent VARCHAR(50) NOT NULL,
    adresse_agent VARCHAR(50) NOT NULL,
    telephone_agent VARCHAR(50) NOT NULL,
    ville_id INT NOT NULL,
    PRIMARY KEY(id_agent),
    CONSTRAINT fk_ville_agent
        FOREIGN KEY(ville_id) REFERENCES ville(id_ville)
);

CREATE TABLE mission (
    id_mission INT AUTO_INCREMENT,
    libelle_mission VARCHAR(50) NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    taux_emission DECIMAL(10,4) NOT NULL,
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

CREATE TABLE type_lieu(
   id_type_lieu INT,
   libelle_type_lieu VARCHAR(50) NOT NULL,
   PRIMARY KEY(id_type_lieu)
);

CREATE TABLE lieu (
    id_lieu INT AUTO_INCREMENT,
    nom_lieu VARCHAR(50) NOT NULL,
    adresse VARCHAR(100) NOT NULL,
    type_lieu_id INT NOT NULL,
    PRIMARY KEY(id_lieu),
    CONSTRAINT fk_type_lieu_lieu
        FOREIGN KEY(type_lieu_id) REFERENCES type_lieu(id_type_lieu)
);

CREATE TABLE etape (
    id_etape INT AUTO_INCREMENT,
    num_ordre INT NOT NULL,
    distance_km INT NOT NULL,
    transport_id INT NOT NULL,
    date_debut DATETIME NOT NULL,
    lieu_id INT NOT NULL,
    date_fin DATETIME NOT NULL,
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
    (NULL, 'Marx', 'Pablo', '6 Rue Etienne Jodelle, 75018 Paris', '+33671010656'),
    (NULL, 'Bonnot', 'Louis', '15 Rue Lemercier, 75017 Paris', '+33765456913'),
    (NULL, 'Avril', 'Irène', '105 Rue Nollet, 75017 Paris', '+33710777099') ,
    (NULL, 'Poulain', 'Angela', '12 Rue Paul Bodin, 75017 Paris', '+33611376109'),
    (NULL, 'Dushesne', 'François-René', '7 Cité des Trois Bornes, 75011 Paris', '+33647516042'),
    (NULL, 'Audibert', 'Marianne', '16 Rue Lord Byron, 75008 Paris', '+33787476891'),
    (NULL, 'Chauvet', 'Justin', '15 Av. Beaucour, 75008 Paris', '+33738268335'),
    (NULL, 'Vernet', 'Sandie', '7 Rue Portalis, 75008 Paris', '+33726856065'),
    (NULL, 'Dreyfus', 'Muriel', '10 Rue Claude Pouillet, 75017 Paris', '+33639566017'),
    (NULL, 'Blaise', 'Pascal', '2 Imp. Marie Blanche, 75018 Paris', '+33772669800');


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


INSERT INTO mission (id_mission, libelle_mission, date_debut, date_fin, agent_id) VALUES
    (NULL, 'Conference informatique', '2026-01-15', '2026-01-17', 1),
    (NULL, 'Reunion laboratoire', '2026-02-03', '2026-02-04', 2),
    (NULL, 'Formation scientifique', '2026-02-12', '2026-02-14', 3),
    (NULL, 'Colloque environnement', '2026-03-05', '2026-03-07', 4),
    (NULL, 'Seminaire informatique', '2026-03-18', '2026-03-20', 5),
    (NULL, 'Visite partenaire', '2026-04-08', '2026-04-09', 6),
    (NULL, 'Conference recherche', '2026-04-21', '2026-04-23', 7),
    (NULL, 'Formation professionnelle', '2026-05-11', '2026-05-13', 8),
    (NULL, 'Reunion scientifique', '2026-05-25', '2026-05-26', 9),
    (NULL, 'Projet collaboratif', '2026-06-02', '2026-06-05', 10);


INSERT INTO etape (id_etape, num_ordre, distance_km, transport_id, lieu_id, lieu_1_id, mission_id) VALUES
    (NULL, 1, 465, 3, 1, 2, 1),
    (NULL, 2, 465, 3, 2, 1, 1),
    (NULL, 1, 225, 1, 1, 4, 2),
    (NULL, 2, 225, 1, 4, 1, 2),
    (NULL, 1, 600, 10, 1, 5, 3),
    (NULL, 2, 600, 10, 5, 1, 3),
    (NULL, 1, 680, 4, 1, 6, 4),
    (NULL, 2, 680, 4, 6, 1, 4),
    (NULL, 1, 385, 3, 1, 7, 5),
    (NULL, 2, 385, 3, 7, 1, 5),
    (NULL, 1, 465, 2, 1, 2, 6),
    (NULL, 2, 465, 2, 2, 1, 6),
    (NULL, 1, 490, 5, 1, 8, 7),
    (NULL, 2, 490, 5, 8, 1, 7),
    (NULL, 1, 930, 4, 1, 9, 8),
    (NULL, 2, 930, 4, 9, 1, 8),
    (NULL, 1, 750, 10, 1, 10, 9),
    (NULL, 2, 750, 10, 10, 1, 9),
    (NULL, 1, 775, 3, 1, 3, 10),
    (NULL, 2, 775, 3, 3, 1, 10);


-- R1 : bilan carbone total en KG de CO2 pour toutes les missions

SELECT SUM(etape.distance_km * transport.taux_co2_km) / 1000 AS co2_total_kg
FROM etape
JOIN transport ON etape.transport_id = transport.id_transport;

-- R2 : émissions de CO2 par type de transport du + polluant au - polluant

SELECT transport.nom_transport, SUM(etape.distance_km * transport.taux_co2_km) / 1000 AS co2_kg
FROM etape
JOIN transport ON etape.transport_id = transport.id_transport
GROUP BY transport.id_transport, transport.nom_transport
ORDER BY co2_kg DESC;

-- R3 : émissions de CO2 par agent du + polluant au - polluant

SELECT agent.nom_agent, agent.prenom_agent, SUM(etape.distance_km * transport.taux_co2_km) / 1000 AS co2_kg
FROM agent
JOIN mission ON mission.agent_id = agent.id_agent
JOIN etape ON etape.mission_id = mission.id_mission
JOIN transport ON etape.transport_id = transport.id_transport
GROUP BY agent.id_agent, agent.nom_agent, agent.prenom_agent
ORDER BY co2_kg DESC;

-- R4 : Comparaison CO2 avion et TGV 

SELECT SUM(etape.distance_km * transport.taux_co2_km) / 1000 AS co2_avion_kg,
       SUM(etape.distance_km * 2) / 1000 AS co2_si_tgv_kg
FROM etape
JOIN transport ON etape.transport_id = transport.id_transport
WHERE transport.nom_transport = 'Avion';
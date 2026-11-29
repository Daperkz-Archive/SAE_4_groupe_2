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
    salaire DECIMAL(12,2) NOT NULL,
    ville_id INT NOT NULL,
    PRIMARY KEY(id_agent),
    CONSTRAINT fk_ville_agent
        FOREIGN KEY(ville_id) REFERENCES ville(id_ville)
);

CREATE TABLE mission (
    id_mission INT AUTO_INCREMENT,
    libelle_mission VARCHAR(50) NOT NULL,
    nbr_etape INT,
    date_debut DATE,
    date_fin DATE,
    taux_emission DECIMAL(10,4),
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
    surface_m2 DECIMAL(10,2) NOT NULL,
    type_lieu_id INT NOT NULL,
    PRIMARY KEY(id_lieu),
    CONSTRAINT fk_type_lieu_lieu
        FOREIGN KEY(type_lieu_id) REFERENCES type_lieu(id_type_lieu)
);

CREATE TABLE etape (
    id_etape INT NOT NULL AUTO_INCREMENT,
    num_ordre INT,
    distance_km INT,
    transport_id INT NOT NULL,
    date_debut DATETIME,
    lieu_id INT NOT NULL,
    date_fin DATETIME,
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


INSERT INTO ville(id_ville, libelle_ville, code_postale) VALUES
    (1, 'Paris', 75000),
    (2, 'Bordeaux', 33000),
    (3, 'Lyon', 69001);


INSERT INTO agent(id_agent, nom_agent, prenom_agent, adresse_agent, telephone_agent, salaire, ville_id) VALUES
    (NULL, 'Marx', 'Pablo', '6 Rue Etienne Jodelle', '+33671010656', 2850.00, 1),
    (NULL, 'Bonnot', 'Louis', '15 Rue Lemercier', '+33765456913', 3120.00, 1),
    (NULL, 'Avril', 'Irène', '105 Rue Nollet', '+33710777099', 2680.00, 1),
    (NULL, 'Poulain', 'Angela', '12 Rue Paul Bodin', '+33611376109', 2940.00, 1),
    (NULL, 'Dushesne', 'François-René', '7 Cité des Trois Bornes', '+33647516042', 3275.00, 1),
    (NULL, 'Audibert', 'Marianne', '16 Rue Lord Byron', '+33787476891', 2760.00, 1),
    (NULL, 'Chauvet', 'Justin', '15 Av. Beaucour', '+33738268335', 3050.00, 1),
    (NULL, 'Vernet', 'Sandie', '7 Rue Portalis', '+33726856065', 2890.00, 1),
    (NULL, 'Dreyfus', 'Muriel', '10 Rue Claude Pouillet', '+33639566017', 3180.00, 1),
    (NULL, 'Blaise', 'Pascal', '2 Imp. Marie Blanche', '+33772669800', 2725.00, 1);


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


INSERT INTO type_lieu(id_type_lieu, libelle_type_lieu) VALUES
    (1, 'Ville'),
    (2, 'Entreprise'),
    (3, 'Universite'),
    (4, 'Centre de recherche'),
    (5, 'Centre de conference'),
    (6, 'Parc des expositions'),
    (7, 'Lieu evenementiel');



INSERT INTO lieu (id_lieu, nom_lieu, adresse, surface_m2, type_lieu_id) VALUES
    (NULL, 'Palais des Congres de Paris', '2 Place de la Porte Maillot, 75017 Paris', 72000.00, 5),
    (NULL, 'Palais Brongniart', '16 Place de la Bourse, 75002 Paris', 4500.00, 5),
    (NULL, 'Sorbonne Universite', '21 Rue de l Ecole de Medecine, 75006 Paris', 18500.00, 3),
    (NULL, 'Maison de la Chimie', '28 Rue Saint-Dominique, 75007 Paris', 5200.00, 5),
    (NULL, 'Palais des Congres de Bordeaux', 'Avenue Jean Gabriel Domergue, 33300 Bordeaux', 16000.00, 5),
    (NULL, 'Universite de Bordeaux', '351 Cours de la Liberation, 33400 Talence', 92000.00, 3),
    (NULL, 'Hangar 14', '14 Quai des Chartrons, 33000 Bordeaux', 2200.00, 7),
    (NULL, 'Centre de Congres de Lyon', '50 Quai Charles de Gaulle, 69006 Lyon', 24000.00, 5),
    (NULL, 'Universite Claude Bernard Lyon 1', '43 Boulevard du 11 Novembre 1918, 69100 Villeurbanne', 148000.00, 3),
    (NULL, 'Ecole Normale Superieure de Lyon', '15 Parvis Rene Descartes, 69007 Lyon', 35000.00, 3);


INSERT INTO mission (id_mission, libelle_mission, nbr_etape, date_debut, date_fin, taux_emission, agent_id) VALUES
    (NULL, 'Conference informatique', 2, '2026-01-15', '2026-01-17', 4.6500, 1),
    (NULL, 'Reunion laboratoire', 2, '2026-02-03', '2026-02-04', 86.4000, 2),
    (NULL, 'Formation scientifique', 2, '2026-02-12', '2026-02-14', 2.4000, 3),
    (NULL, 'Colloque environnement', 2, '2026-03-05', '2026-03-07', 346.8000, 4),
    (NULL, 'Seminaire informatique', 2, '2026-03-18', '2026-03-20', 3.8500, 5),
    (NULL, 'Visite partenaire', 2, '2026-04-08', '2026-04-09', 159.0300, 6),
    (NULL, 'Conference recherche', 2, '2026-04-21', '2026-04-23', 78.4000, 7),
    (NULL, 'Formation professionnelle', 2, '2026-05-11', '2026-05-13', 474.3000, 8),
    (NULL, 'Reunion scientifique', 2, '2026-05-25', '2026-05-26', 3.0000, 9),
    (NULL, 'Projet collaboratif', 2, '2026-06-02', '2026-06-05', 7.7500, 10);



INSERT INTO etape (id_etape, num_ordre, distance_km, transport_id, date_debut, lieu_id, date_fin, lieu_1_id, mission_id) VALUES
    (NULL, 1, 465, 3, '2026-01-15 08:00:00', 1, '2026-01-15 12:00:00', 2, 1),
    (NULL, 2, 465, 3, '2026-01-17 14:00:00', 2, '2026-01-17 18:00:00', 1, 1),
    (NULL, 1, 225, 1, '2026-02-03 08:00:00', 1, '2026-02-03 11:00:00', 4, 2),
    (NULL, 2, 225, 1, '2026-02-04 14:00:00', 4, '2026-02-04 17:00:00', 1, 2),
    (NULL, 1, 600, 10, '2026-02-12 07:00:00', 1, '2026-02-12 10:00:00', 5, 3),
    (NULL, 2, 600, 10, '2026-02-14 15:00:00', 5, '2026-02-14 18:00:00', 1, 3),
    (NULL, 1, 680, 4, '2026-03-05 07:00:00', 1, '2026-03-05 09:00:00', 6, 4),
    (NULL, 2, 680, 4, '2026-03-07 17:00:00', 6, '2026-03-07 19:00:00', 1, 4),
    (NULL, 1, 385, 3, '2026-03-18 08:00:00', 1, '2026-03-18 11:00:00', 7, 5),
    (NULL, 2, 385, 3, '2026-03-20 14:00:00', 7, '2026-03-20 17:00:00', 1, 5),
    (NULL, 1, 465, 2, '2026-04-08 08:00:00', 1, '2026-04-08 12:00:00', 2, 6),
    (NULL, 2, 465, 2, '2026-04-09 14:00:00', 2, '2026-04-09 18:00:00', 1, 6),
    (NULL, 1, 490, 5, '2026-04-21 08:00:00', 1, '2026-04-21 11:00:00', 8, 7),
    (NULL, 2, 490, 5, '2026-04-23 14:00:00', 8, '2026-04-23 17:00:00', 1, 7),
    (NULL, 1, 930, 4, '2026-05-11 07:00:00', 1, '2026-05-11 09:00:00', 9, 8),
    (NULL, 2, 930, 4, '2026-05-13 17:00:00', 9, '2026-05-13 19:00:00', 1, 8),
    (NULL, 1, 750, 10, '2026-05-25 07:00:00', 1, '2026-05-25 10:00:00', 10, 9),
    (NULL, 2, 750, 10, '2026-05-26 14:00:00', 10, '2026-05-26 17:00:00', 1, 9),
    (NULL, 1, 775, 3, '2026-06-02 08:00:00', 1, '2026-06-02 12:00:00', 3, 10),
    (NULL, 2, 775, 3, '2026-06-05 14:00:00', 3, '2026-06-05 18:00:00', 1, 10);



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

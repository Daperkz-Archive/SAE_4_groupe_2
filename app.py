from flask import Flask, g, render_template, flash, redirect, request
import pymysql.cursors


app = Flask(__name__)
app.secret_key = 'une cle(token) : grain de sel(any random string)'
app.config["TEMPLATES_AUTO_RELOAD"] = True


def get_db():
    if 'db' not in g:
        g.db = pymysql.connect(
            host="localhost",
            user="login",
            password="secret",
            database="BDD_s1_projet",
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
    return g.db


@app.teardown_appcontext
def teardown_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def activate_db_options(db):
    cursor = db.cursor()
    cursor.execute("SHOW VARIABLES LIKE 'sql_mode'")
    result = cursor.fetchone()
    if result:
        modes = result["Value"].split(',')
        if 'ONLY_FULL_GROUP_BY' not in modes:
            cursor.execute(
                "SET sql_mode=(SELECT CONCAT(@@sql_mode,"
                "',ONLY_FULL_GROUP_BY'))"
            )
            db.commit()
        else:
            print("MySQL : mode ONLY_FULL_GROUP_BY ok")
    cursor.execute("SHOW VARIABLES LIKE 'lower_case_table_names'")
    result = cursor.fetchone()
    if result:
        if result["Value"] != 0:
            cursor.execute("SET GLOBAL lower_case_table_names = 0")
            db.commit()
        else:
            print('MySQL : variable globale lower_case_table_names=0 ok')
    cursor.close()


@app.route('/', methods=["GET"])
def menu():
    return render_template('layout.html')

# ==============================================================================
#  agent - BELEBBAYDA Yassine
# ==============================================================================

# ==============================================================================
# AGENT
# ==============================================================================

AGENT_SHOW_ROUTE = '/agent/show'
AGENT_SHOW_PAGE = 'agent/show_agent.html'

AGENT_ADD_ROUTE = '/agent/add'
AGENT_ADD_PAGE = 'agent/add_agent.html'

AGENT_EDIT_ROUTE = '/agent/edit'
AGENT_EDIT_PAGE = 'agent/edit_agent.html'

AGENT_DELETE_ROUTE = '/agent/delete'

AGENT_ETAT_ROUTE = '/agent/etat'
AGENT_ETAT_PAGE = 'agent/etat_agent.html'

@app.route(AGENT_SHOW_ROUTE, methods=["GET"])
def agent_show():

    mycursor = get_db().cursor()

    sql = '''
        SELECT
            agent.id_agent AS id,
            agent.nom_agent AS nom,
            agent.prenom_agent AS prenom,
            agent.adresse_agent AS adresse,
            agent.telephone_agent AS telephone,
            agent.salaire AS salaire,
            agent.ville_id AS id_ville,
            ville.libelle_ville AS ville,
            COUNT(mission.id_mission) AS nbr_missions
        FROM agent
        LEFT JOIN ville
            ON ville.id_ville = agent.ville_id
        LEFT JOIN mission
            ON mission.agent_id = agent.id_agent
        GROUP BY
            agent.id_agent,
            agent.nom_agent,
            agent.prenom_agent,
            agent.adresse_agent,
            agent.telephone_agent,
            agent.salaire,
            agent.ville_id,
            ville.libelle_ville
        ORDER BY agent.id_agent;
    '''

    mycursor.execute(sql)
    liste_agents = mycursor.fetchall()

    return render_template(
        AGENT_SHOW_PAGE,
        agents=liste_agents
    )

@app.route(AGENT_ADD_ROUTE, methods=["GET"])
def agent_add():

    mycursor = get_db().cursor()

    sql = '''
        SELECT
            id_ville AS id,
            libelle_ville AS nom
        FROM ville
        ORDER BY libelle_ville;
    '''

    mycursor.execute(sql)
    villes = mycursor.fetchall()

    return render_template(
        AGENT_ADD_PAGE,
        villes=villes
    )

@app.route(AGENT_ADD_ROUTE, methods=["POST"])
def valid_add_agent():

    nom = request.form.get('nom') or None
    prenom = request.form.get('prenom') or None
    adresse = request.form.get('adresse') or None
    telephone = request.form.get('telephone') or None
    salaire = request.form.get('salaire') or None
    ville_id = request.form.get('ville_id') or None

    if not all([nom, prenom, adresse, telephone, salaire, ville_id]):
        flash("Veuillez remplir tous les champs.", "alert-warning")
        return redirect(AGENT_ADD_ROUTE)

    try:
        salaire = float(salaire)
        ville_id = int(ville_id)

        if salaire < 0:
            raise ValueError

    except ValueError:
        flash("Veuillez saisir un salaire et une ville valides.", "alert-warning")
        return redirect(AGENT_ADD_ROUTE)

    mycursor = get_db().cursor()

    sql = '''
        INSERT INTO agent (
            nom_agent,
            prenom_agent,
            adresse_agent,
            telephone_agent,
            salaire,
            ville_id
        )
        VALUES (%s, %s, %s, %s, %s, %s);
    '''

    args = (nom, prenom, adresse, telephone, salaire, ville_id)

    mycursor.execute(sql, args)
    get_db().commit()

    flash("Agent ajouté avec succès.", "alert-success")

    return redirect(AGENT_SHOW_ROUTE)

@app.route(AGENT_EDIT_ROUTE, methods=["GET"])
def edit_agent():

    agent_id = request.args.get('id')

    if not agent_id or not agent_id.isnumeric():
        flash("Identifiant agent invalide.", "alert-danger")
        return redirect(AGENT_SHOW_ROUTE)

    mycursor = get_db().cursor()

    sql = '''
        SELECT
            id_agent AS id,
            nom_agent AS nom,
            prenom_agent AS prenom,
            adresse_agent AS adresse,
            telephone_agent AS telephone,
            salaire AS salaire,
            ville_id AS ville_id
        FROM agent
        WHERE id_agent = %s;
    '''

    mycursor.execute(sql, (agent_id,))
    agent = mycursor.fetchone()

    if agent is None:
        flash("Agent introuvable.", "alert-danger")
        return redirect(AGENT_SHOW_ROUTE)

    sql = '''
        SELECT
            id_ville AS id,
            libelle_ville AS nom
        FROM ville
        ORDER BY libelle_ville;
    '''

    mycursor.execute(sql)
    villes = mycursor.fetchall()

    return render_template(
        AGENT_EDIT_PAGE,
        agent=agent,
        villes=villes
    )


@app.route(AGENT_EDIT_ROUTE, methods=["POST"])
def valid_edit_agent():

    agent_id = request.form.get('id')
    nom = request.form.get('nom') or None
    prenom = request.form.get('prenom') or None
    adresse = request.form.get('adresse') or None
    telephone = request.form.get('telephone') or None
    salaire = request.form.get('salaire') or None
    ville_id = request.form.get('ville_id') or None

    if not agent_id or not agent_id.isnumeric():
        flash("Identifiant agent invalide.", "alert-danger")
        return redirect(AGENT_SHOW_ROUTE)

    if not all([nom, prenom, adresse, telephone, salaire, ville_id]):
        flash("Veuillez remplir tous les champs.", "alert-warning")
        return redirect(f"{AGENT_EDIT_ROUTE}?id={agent_id}")

    try:
        salaire = float(salaire)
        ville_id = int(ville_id)

        if salaire < 0:
            raise ValueError

    except ValueError:
        flash("Veuillez saisir un salaire et une ville valides.", "alert-warning")
        return redirect(f"{AGENT_EDIT_ROUTE}?id={agent_id}")

    mycursor = get_db().cursor()

    sql = '''
        UPDATE agent SET
            nom_agent = %s,
            prenom_agent = %s,
            adresse_agent = %s,
            telephone_agent = %s,
            salaire = %s,
            ville_id = %s
        WHERE id_agent = %s;
    '''

    args = (
        nom,
        prenom,
        adresse,
        telephone,
        salaire,
        ville_id,
        agent_id
    )

    mycursor.execute(sql, args)
    get_db().commit()

    flash("Agent modifié avec succès.", "alert-success")

    return redirect(AGENT_SHOW_ROUTE)

@app.route(AGENT_DELETE_ROUTE, methods=["GET"])
def delete_agent():

    agent_id = request.args.get('id')

    if not agent_id or not agent_id.isnumeric():
        flash("Identifiant agent invalide.", "alert-danger")
        return redirect(AGENT_SHOW_ROUTE)

    mycursor = get_db().cursor()

    sql = '''
        SELECT COUNT(*) AS total
        FROM mission
        WHERE agent_id = %s;
    '''

    mycursor.execute(sql, (agent_id,))
    resultat = mycursor.fetchone()

    if resultat['total'] > 0:
        flash(
            "Impossible de supprimer cet agent : il possède des missions.",
            "alert-danger"
        )
        return redirect(AGENT_SHOW_ROUTE)

    sql = '''
        DELETE FROM agent
        WHERE id_agent = %s;
    '''

    mycursor.execute(sql, (agent_id,))
    get_db().commit()

    flash("Agent supprimé avec succès.", "alert-warning")

    return redirect(AGENT_SHOW_ROUTE)

@app.route(AGENT_ETAT_ROUTE, methods=["GET"])
def agent_etat():

    mycursor = get_db().cursor()

    ville_id = request.args.get('ville_id')
    agent_id = request.args.get('agent_id')
    salaire_min = request.args.get('salaire_min')
    salaire_max = request.args.get('salaire_max')

    sql = '''
        SELECT id_ville AS id, libelle_ville AS nom
        FROM ville;
    '''
    mycursor.execute(sql)
    villes = mycursor.fetchall()

    sql = '''
        SELECT id_agent AS id, nom_agent AS nom, prenom_agent AS prenom
        FROM agent;
    '''
    mycursor.execute(sql)
    agents = mycursor.fetchall()

    conditions = []
    args = []

    if ville_id:
        conditions.append("agent.ville_id = %s")
        args.append(ville_id)

    if agent_id:
        conditions.append("agent.id_agent = %s")
        args.append(agent_id)

    if salaire_min:
        conditions.append("agent.salaire >= %s")
        args.append(salaire_min)

    if salaire_max:
        conditions.append("agent.salaire <= %s")
        args.append(salaire_max)

    where_sql = ""
    if conditions:
        where_sql = "WHERE " + " AND ".join(conditions)

    sql = f'''
        SELECT
            agent.id_agent AS id,
            agent.nom_agent AS nom,
            agent.prenom_agent AS prenom,
            agent.adresse_agent AS adresse,
            agent.telephone_agent AS telephone,
            agent.salaire AS salaire,
            ville.libelle_ville AS ville,
            COUNT(mission.id_mission) AS nbr_missions
        FROM agent
        LEFT JOIN ville
            ON ville.id_ville = agent.ville_id
        LEFT JOIN mission
            ON mission.agent_id = agent.id_agent
        {where_sql}
        GROUP BY
            agent.id_agent,
            agent.nom_agent,
            agent.prenom_agent,
            agent.adresse_agent,
            agent.telephone_agent,
            agent.salaire,
            ville.libelle_ville
        ORDER BY agent.id_agent;
    '''

    mycursor.execute(sql, args)
    liste_agents = mycursor.fetchall()

    sql = f'''
        SELECT COUNT(*) AS total
        FROM agent
        {where_sql};
    '''

    mycursor.execute(sql, args)
    total_agents = mycursor.fetchone()['total']

    sql = f'''
        SELECT AVG(agent.salaire) AS moyenne
        FROM agent
        {where_sql};
    '''

    mycursor.execute(sql, args)
    moyenne_salaire = mycursor.fetchone()['moyenne']

    sql = f'''
        SELECT
            ville.libelle_ville AS ville,
            COUNT(agent.id_agent) AS nombre_agents
        FROM agent
        LEFT JOIN ville
            ON ville.id_ville = agent.ville_id
        {where_sql}
        GROUP BY ville.id_ville, ville.libelle_ville
        ORDER BY ville.libelle_ville;
    '''

    mycursor.execute(sql, args)
    agents_par_ville = mycursor.fetchall()

    sql = f'''
        SELECT
            mission.id_mission AS id_mission,
            mission.libelle_mission AS libelle_mission,
            agent.id_agent AS agent_id,
            agent.nom_agent AS nom_agent,
            agent.prenom_agent AS prenom_agent
        FROM mission
        INNER JOIN agent
            ON agent.id_agent = mission.agent_id
        {where_sql}
        ORDER BY agent.id_agent, mission.id_mission;
    '''

    mycursor.execute(sql, args)
    liste_missions = mycursor.fetchall()

    return render_template(
        AGENT_ETAT_PAGE,
        villes=villes,
        agents=agents,
        liste_agents=liste_agents,
        total_agents=total_agents,
        moyenne_salaire=moyenne_salaire,
        agents_par_ville=agents_par_ville,
        liste_missions=liste_missions,
        ville_id=ville_id,
        agent_id=agent_id,
        salaire_min=salaire_min,
        salaire_max=salaire_max
    )

# ==============================================================================
#  mission - BEN AHMED Louay
# =================resultat=============================================================


MISSION_SHOW_ROUTE = '/mission/show'
MISSION_SHOW_PAGE = 'mission/show_mission.html'
MISSION_ADD_ROUTE = '/mission/add'
MISSION_ADD_PAGE = 'mission/add_mission.html'
MISSION_EDIT_ROUTE = '/mission/edit'
MISSION_EDIT_PAGE = 'mission/edit_mission.html'
MISSION_DELETE_ROUTE = '/mission/delete'
MISSION_DELETE_PAGE = 'mission/delete_mission.html'
MISSION_ETAT_ROUTE = '/mission/etat'
MISSION_ETAT_PAGE = 'mission/etat_mission.html'


@app.route(MISSION_SHOW_ROUTE, methods=["GET"])
def show_mission():
    mycursor = get_db().cursor()
    sql = '''
        SELECT
            mission.id_mission          AS id,
            mission.libelle_mission     AS libelleMission,
            mission.nbr_etape           AS nbrEtape,
            mission.taux_emission       AS tauxEmission,
            mission.date_debut          AS dateDebut,
            mission.date_fin            AS dateFin,
            mission.agent_id            AS agent_id,
            agent.nom_agent             AS nomAgent,
            agent.prenom_agent          AS prenomAgent,
            COUNT(etape.id_etape)       AS nbrEtapesLiees
        FROM mission
        INNER JOIN agent ON
            agent.id_agent = mission.agent_id
        LEFT JOIN etape ON
            etape.mission_id = mission.id_mission
        GROUP BY
            mission.id_mission,
            mission.libelle_mission,
            mission.nbr_etape,
            mission.taux_emission,
            mission.date_debut,
            mission.date_fin,
            mission.agent_id,
            agent.nom_agent,
            agent.prenom_agent
        ORDER BY mission.libelle_mission;
    '''
    mycursor.execute(sql)
    liste_missions = mycursor.fetchall()
    return render_template(MISSION_SHOW_PAGE, missions=liste_missions)


@app.route(MISSION_ADD_ROUTE, methods=["GET"])
def add_mission():
    mycursor = get_db().cursor()
    sql = '''
        SELECT
            id_agent        AS id,
            nom_agent       AS nom,
            prenom_agent    AS prenom
        FROM agent
        ORDER BY nom_agent;
    '''
    mycursor.execute(sql)
    agents = mycursor.fetchall()
    return render_template(MISSION_ADD_PAGE, agents=agents)


@app.route(MISSION_ADD_ROUTE, methods=["POST"])
def valid_add_mission():
    libelle_mission = request.form.get('libelleMission')
    nbr_etape = request.form.get('nbrEtape') or None
    taux_emission = request.form.get('tauxEmission') or None
    date_debut = request.form.get('date_debut') or None
    date_fin = request.form.get('date_fin') or None
    agent_id = request.form.get('agent_id')

    mycursor = get_db().cursor()
    sql = '''
        INSERT INTO mission(
            id_mission,
            libelle_mission,
            nbr_etape,
            taux_emission,
            date_debut,
            date_fin,
            agent_id
        ) VALUES
            (NULL, %s, %s, %s, %s, %s, %s);
    '''
    args = (
        libelle_mission,
        nbr_etape,
        taux_emission,
        date_debut,
        date_fin,
        agent_id
    )
    mycursor.execute(sql, args)
    get_db().commit()

    message = (
        f"Ajout d'une mission - libellé: {libelle_mission} "
        f"- nombre d'étapes: {nbr_etape} "
        f"- taux d'émission: {taux_emission} "
        f"- date de début: {date_debut} - date de fin: {date_fin} "
        f"- id de l'agent: {agent_id}"
    )
    print(message)
    flash(message, 'alert-success')
    return redirect(MISSION_SHOW_ROUTE)


@app.route(MISSION_EDIT_ROUTE, methods=["GET"])
def edit_mission():
    mission_id = request.args.get('id')

    mycursor = get_db().cursor()
    sql = '''
        SELECT
            id_mission          AS id,
            libelle_mission     AS libelleMission,
            nbr_etape           AS nbrEtape,
            taux_emission       AS tauxEmission,
            date_debut          AS dateDebut,
            date_fin            AS dateFin,
            agent_id            AS agent_id
        FROM mission
        WHERE id_mission = %s;
    '''
    args = (mission_id,)
    mycursor.execute(sql, args)
    mission = mycursor.fetchone()

    sql = '''
        SELECT
            id_agent        AS id,
            nom_agent       AS nom,
            prenom_agent    AS prenom
        FROM agent
        ORDER BY nom_agent;
    '''
    mycursor.execute(sql)
    agents = mycursor.fetchall()

    return render_template(
        MISSION_EDIT_PAGE,
        mission=mission,
        agents=agents
    )


@app.route(MISSION_EDIT_ROUTE, methods=["POST"])
def valid_edit_mission():
    mission_id = request.form.get('id')
    libelle_mission = request.form.get('libelleMission')
    nbr_etape = request.form.get('nbrEtape') or None
    taux_emission = request.form.get('tauxEmission') or None
    date_debut = request.form.get('dateDebut') or None
    date_fin = request.form.get('dateFin') or None
    agent_id = request.form.get('agent_id')

    mycursor = get_db().cursor()
    sql = '''
        UPDATE mission SET
            libelle_mission = %s,
            nbr_etape = %s,
            taux_emission = %s,
            date_debut = %s,
            date_fin = %s,
            agent_id = %s
        WHERE id_mission = %s;
    '''
    args = (
        libelle_mission,
        nbr_etape,
        taux_emission,
        date_debut,
        date_fin,
        agent_id,
        mission_id
    )
    mycursor.execute(sql, args)
    get_db().commit()

    message = (
        f"Modification de la mission d'id: {mission_id} "
        f"- libellé: {libelle_mission} "
        f"- nombre d'étapes: {nbr_etape} "
        f"- taux d'émission: {taux_emission} "
        f"- date de début: {date_debut} - date de fin: {date_fin} "
        f"- id de l'agent: {agent_id}"
    )
    print(message)
    flash(message, 'alert-success')
    return redirect(MISSION_SHOW_ROUTE)


@app.route(MISSION_DELETE_ROUTE, methods=["GET"])
def delete_mission():
    mission_id = request.args.get('id')
    etape_id = request.args.get('id_etape')

    mycursor = get_db().cursor()

    if etape_id is not None:
        sql = '''
            DELETE FROM etape
            WHERE id_etape = %s;
        '''
        args = (etape_id,)
        mycursor.execute(sql, args)
        get_db().commit()
        message = f"Suppression de l'étape d'id: {etape_id}"
        print(message)
        flash(message, 'alert-warning')

    sql = '''
        SELECT
            id_mission          AS id,
            libelle_mission     AS libelleMission
        FROM mission
        WHERE id_mission = %s;
    '''
    args = (mission_id,)
    mycursor.execute(sql, args)
    mission = mycursor.fetchone()

    sql = '''
        SELECT
            id_etape        AS id,
            num_ordre       AS numOrdre,
            distance_km     AS distanceKm,
            date_debut      AS dateDebut
        FROM etape
        WHERE mission_id = %s
        ORDER BY num_ordre;
    '''
    mycursor.execute(sql, args)
    etapes = mycursor.fetchall()

    if len(etapes) > 0:
        return render_template(
            MISSION_DELETE_PAGE,
            mission=mission,
            etapes=etapes
        )

    sql = '''
        DELETE FROM mission
        WHERE id_mission = %s;
    '''
    mycursor.execute(sql, args)
    get_db().commit()

    message = (
        f"Suppression de la mission d'id: {mission_id} "
        f"- libellé: {mission['libelleMission']}"
    )
    print(message)
    flash(message, 'alert-warning')
    return redirect(MISSION_SHOW_ROUTE)


@app.route(MISSION_ETAT_ROUTE, methods=["GET"])
def etat_mission():
    mycursor = get_db().cursor()
    sql = '''
        SELECT
            id_agent        AS id,
            nom_agent       AS nom,
            prenom_agent    AS prenom
        FROM agent
        ORDER BY nom_agent;
    '''
    mycursor.execute(sql)
    agents = mycursor.fetchall()

    sql = '''
        SELECT
            COUNT(mission.id_mission)   AS nbrMissions,
            SUM(mission.nbr_etape)      AS nbrEtapeTotal,
            SUM(mission.taux_emission)  AS tauxEmissionTotal,
            AVG(mission.taux_emission)  AS tauxEmissionMoyen
        FROM mission;
    '''
    mycursor.execute(sql)
    bilan = mycursor.fetchone()

    sql = '''
        SELECT
            mission.id_mission                      AS id,
            mission.libelle_mission                 AS libelleMission,
            mission.nbr_etape                       AS nbrEtape,
            mission.taux_emission                   AS tauxEmission,
            mission.date_debut                      AS dateDebut,
            mission.date_fin                        AS dateFin,
            mission.date_fin - mission.date_debut   AS duree,
            mission.agent_id                        AS agent_id,
            agent.nom_agent                         AS nomAgent,
            agent.prenom_agent                      AS prenomAgent,
            COUNT(etape.id_etape)                   AS nbrEtapesLiees
        FROM mission
        INNER JOIN agent ON
            agent.id_agent = mission.agent_id
        LEFT JOIN etape ON
            etape.mission_id = mission.id_mission
        GROUP BY
            mission.id_mission,
            mission.libelle_mission,
            mission.nbr_etape,
            mission.taux_emission,
            mission.date_debut,
            mission.date_fin,
            mission.agent_id,
            agent.nom_agent,
            agent.prenom_agent
        ORDER BY mission.date_debut;
    '''
    mycursor.execute(sql)
    missions = mycursor.fetchall()

    return render_template(
        MISSION_ETAT_PAGE,
        agents=agents,
        missions=missions,
        bilan=bilan
    )


@app.route(MISSION_ETAT_ROUTE, methods=["POST"])
def valid_etat_mission():
    agent_id = request.form.get('agent_id')
    date_debut = request.form.get('dateDebut')
    date_fin = request.form.get('dateFin')

    mycursor = get_db().cursor()
    sql = '''
        SELECT
            id_agent        AS id,
            nom_agent       AS nom,
            prenom_agent    AS prenom
        FROM agent
        ORDER BY nom_agent;
    '''
    mycursor.execute(sql)
    agents = mycursor.fetchall()

    if date_debut or date_fin:
        if date_debut and date_fin and date_debut <= date_fin:
            message = (
                f"filtre sur l'agent : {agent_id} "
                f"entre le {date_debut} et le {date_fin}"
            )
            print(message)
            flash(message, 'alert-success')
            sql_bilan = '''
                SELECT
                    COUNT(mission.id_mission)   AS nbrMissions,
                    SUM(mission.nbr_etape)      AS nbrEtapeTotal,
                    SUM(mission.taux_emission)  AS tauxEmissionTotal,
                    AVG(mission.taux_emission)  AS tauxEmissionMoyen
                FROM mission
                WHERE mission.agent_id = %s
                    AND mission.date_debut >= %s
                    AND mission.date_fin <= %s;
            '''
            sql_missions = '''
                SELECT
                    mission.id_mission                      AS id,
                    mission.libelle_mission                 AS libelleMission,
                    mission.nbr_etape                       AS nbrEtape,
                    mission.taux_emission                   AS tauxEmission,
                    mission.date_debut                      AS dateDebut,
                    mission.date_fin                        AS dateFin,
                    mission.date_fin - mission.date_debut   AS duree,
                    mission.agent_id                        AS agent_id,
                    agent.nom_agent                         AS nomAgent,
                    agent.prenom_agent                      AS prenomAgent,
                    COUNT(etape.id_etape)                   AS nbrEtapesLiees
                FROM mission
                INNER JOIN agent ON
                    agent.id_agent = mission.agent_id
                LEFT JOIN etape ON
                    etape.mission_id = mission.id_mission
                WHERE mission.agent_id = %s
                    AND mission.date_debut >= %s
                    AND mission.date_fin <= %s
                GROUP BY
                    mission.id_mission,
                    mission.libelle_mission,
                    mission.nbr_etape,
                    mission.taux_emission,
                    mission.date_debut,
                    mission.date_fin,
                    mission.agent_id,
                    agent.nom_agent,
                    agent.prenom_agent
                ORDER BY mission.date_debut;
            '''
            args = (agent_id, date_debut, date_fin)
            mycursor.execute(sql_bilan, args)
            bilan = mycursor.fetchone()
            mycursor.execute(sql_missions, args)
            missions = mycursor.fetchall()
        else:
            message = (
                "Veuillez saisir une date de début "
                "inférieure ou égale à la date de fin"
            )
            print(message)
            flash(message, 'alert-warning')
            return redirect(MISSION_ETAT_ROUTE)
    else:
        message = f"filtre sur l'agent : {agent_id}"
        print(message)
        flash(message, 'alert-success')
        sql_bilan = '''
            SELECT
                COUNT(mission.id_mission)   AS nbrMissions,
                SUM(mission.nbr_etape)      AS nbrEtapeTotal,
                SUM(mission.taux_emission)  AS tauxEmissionTotal,
                AVG(mission.taux_emission)  AS tauxEmissionMoyen
            FROM mission
            WHERE mission.agent_id = %s;
        '''
        sql_missions = '''
            SELECT
                mission.id_mission                      AS id,
                mission.libelle_mission                 AS libelleMission,
                mission.nbr_etape                       AS nbrEtape,
                mission.taux_emission                   AS tauxEmission,
                mission.date_debut                      AS dateDebut,
                mission.date_fin                        AS dateFin,
                mission.date_fin - mission.date_debut   AS duree,
                mission.agent_id                        AS agent_id,
                agent.nom_agent                         AS nomAgent,
                agent.prenom_agent                      AS prenomAgent,
                COUNT(etape.id_etape)                   AS nbrEtapesLiees
            FROM mission
            INNER JOIN agent ON
                agent.id_agent = mission.agent_id
            LEFT JOIN etape ON
                etape.mission_id = mission.id_mission
            WHERE mission.agent_id = %s
            GROUP BY
                mission.id_mission,
                mission.libelle_mission,
                mission.nbr_etape,
                mission.taux_emission,
                mission.date_debut,
                mission.date_fin,
                mission.agent_id,
                agent.nom_agent,
                agent.prenom_agent
            ORDER BY mission.date_debut;
        '''
        args = (agent_id,)
        mycursor.execute(sql_bilan, args)
        bilan = mycursor.fetchone()
        mycursor.execute(sql_missions, args)
        missions = mycursor.fetchall()

    return render_template(
        MISSION_ETAT_PAGE,
        agents=agents,
        missions=missions,
        bilan=bilan,
        agent_id=int(agent_id),
        dateDebut=date_debut,
        dateFin=date_fin
    )

# ==============================================================================
#  etape - CONCHIN August
# ==============================================================================


ETAPE_SHOW_ROUTE = '/etape/show'
ETAPE_SHOW_PAGE = 'etape/show_etape.html'
ETAPE_ADD_ROUTE = '/etape/add'
ETAPE_ADD_PAGE = 'etape/add_etape.html'
ETAPE_EDIT_ROUTE = '/etape/edit'
ETAPE_EDIT_PAGE = 'etape/edit_etape.html'
ETAPE_DELETE_ROUTE = '/etape/delete'
ETAPE_ETAT_ROUTE = '/etape/etat'
ETAPE_ETAT_PAGE = 'etape/etat_etape.html'


@app.route(ETAPE_SHOW_ROUTE, methods=["GET"])
def etape_show():
    mycursor = get_db().cursor()
    sql = '''
        SELECT
            etape.id_etape              AS id,
            etape.num_ordre             AS num_ordre,
            etape.distance_km           AS distance_km,
            etape.date_debut            AS date_debut,
            etape.date_fin              AS date_fin,
            etape.transport_id          AS transport_id,
            etape.lieu_id               AS lieu_depart_id,
            etape.lieu_1_id             AS lieu_arriver_id,
            etape.mission_id            AS mission_id,
            transport.nom_transport     AS nom_transport,
            lieu_depart.nom_lieu        AS nom_lieu_depart,
            lieu_arrivee.nom_lieu       AS nom_lieu_arrivee,
            mission.libelle_mission     AS libelle_mission
        FROM etape
        INNER JOIN transport ON
            transport.id_transport = etape.transport_id
        INNER JOIN lieu AS lieu_depart ON
            lieu_depart.id_lieu = etape.lieu_id
        INNER JOIN lieu AS lieu_arrivee ON
            lieu_arrivee.id_lieu = etape.lieu_1_id
        INNER JOIN mission ON
            mission.id_mission = etape.mission_id
        ORDER BY etape.mission_id, etape.num_ordre, etape.id_etape;
    '''
    mycursor.execute(sql)
    liste_etapes = mycursor.fetchall()
    return render_template(ETAPE_SHOW_PAGE, etapes=liste_etapes)


@app.route(ETAPE_ADD_ROUTE, methods=["GET"])
def etape_add():
    mycursor = get_db().cursor()
    sql = '''
        SELECT
            id_transport AS id,
            nom_transport AS nom
        FROM transport;
    '''
    mycursor.execute(sql)
    transports = mycursor.fetchall()

    sql = '''
            SELECT
                id_lieu AS id,
                nom_lieu AS nom
            FROM lieu;
        '''
    mycursor.execute(sql)
    lieux = mycursor.fetchall()

    sql = '''
            SELECT
                id_mission AS id,
                libelle_mission AS libelle
            FROM mission;
        '''
    mycursor.execute(sql)
    missions = mycursor.fetchall()

    return render_template(
        ETAPE_ADD_PAGE,
        transports=transports,
        lieux=lieux,
        missions=missions
    )


@app.route(ETAPE_ADD_ROUTE, methods=["POST"])
def valid_add_etape():
    """
    validation (soumission) du formulaire pour ajouter une etape
    """
    num_ordre = request.form.get('num_ordre') or None
    distance_km = request.form.get('distance_km') or None
    transport_id = request.form.get('transport_id')
    date_debut = request.form.get('date_debut') or None
    lieu_depart_id = request.form.get('lieu_depart_id')
    date_fin = request.form.get('date_fin') or None
    lieu_arriver_id = request.form.get('lieu_arriver_id')
    mission_id = request.form.get('mission_id')

    if date_debut and date_fin and date_fin < date_debut:
        message = (
            "La date de début doit être égale ou antérieur à la date de fin."
        )
        print(message)
        flash(message, "alert-warning")
        return redirect(ETAPE_ADD_ROUTE)

    if (num_ordre is not None and num_ordre.isnumeric()
            and int(num_ordre) < 1):
        message = "veuillez entrez une valeur supérieur à 1 pour num_ordre."
        print(message)
        flash(message, "alert-warning")
        return redirect(ETAPE_ADD_ROUTE)

    if (distance_km is not None and distance_km.isnumeric() and
            int(distance_km) < 1):
        message = "veuillez entrez une valeur supérieur à 0 pour distance_km."
        print(message)
        flash(message, "alert-warning")
        return redirect(ETAPE_ADD_ROUTE)

    mycursor = get_db().cursor()
    sql = '''
        SELECT *
        FROM etape
        WHERE num_ordre = %s AND mission_id = %s
        LIMIT 1;
    '''
    args = (num_ordre, mission_id)
    mycursor.execute(sql, args)
    etape_existante = mycursor.fetchone()

    if etape_existante:
        message = (
            f"Le numéro d'ordre {num_ordre} "
            "existe déjà dans cette mission."
        )
        print(message)
        flash(
            message,
            'alert-danger'
        )
        return redirect(ETAPE_ADD_ROUTE)

    sql = '''
        INSERT INTO etape(
            id_etape,
            num_ordre,
            distance_km,
            transport_id,
            date_debut,
            lieu_id,
            date_fin,
            lieu_1_id,
            mission_id
        ) VALUES
            (NULL, %s, %s, %s, %s, %s, %s, %s, %s)
    '''
    args = (
        num_ordre,
        distance_km,
        transport_id,
        date_debut,
        lieu_depart_id,
        date_fin,
        lieu_arriver_id,
        mission_id
    )
    mycursor.execute(sql, args)

    sql = '''
        UPDATE mission
        SET nbr_etape = nbr_etape + 1
        WHERE id_mission = %s;
    '''
    mycursor.execute(sql, (mission_id,))
    get_db().commit()

    message = (
        f"Ajout d'une étape n°: {num_ordre} "
        f"- distance en km: {distance_km} - id de transport: {transport_id} "
        f"- date de début: {date_debut} "
        f"- id de lieu de départ: {lieu_depart_id} "
        f"- date de fin: {date_fin} - id de lieu d'arriver: {lieu_arriver_id} "
        f"- id de mission: {mission_id} "
    )
    print(message)
    flash(message, 'alert-success')
    return redirect(ETAPE_SHOW_ROUTE)


@app.route(ETAPE_EDIT_ROUTE, methods=["GET"])
def edit_etape():
    """
    affiche le formulaire pour modifier un type de vetement
    """
    etape_id = request.args.get('id')

    if etape_id is None or not etape_id.isnumeric():
        message = f"etape_id({etape_id}) n'est pas un entier"
        print(message)
        flash(message, 'alert-error')
        return redirect(ETAPE_SHOW_ROUTE)
    etape_id = int(etape_id)

    mycursor = get_db().cursor()
    sql = '''
        SELECT
            etape.id_etape              AS id,
            etape.num_ordre             AS num_ordre,
            etape.distance_km           AS distance_km,
            etape.date_debut            AS date_debut,
            etape.date_fin              AS date_fin,
            etape.transport_id          AS transport_id,
            etape.lieu_id               AS lieu_depart_id,
            etape.lieu_1_id             AS lieu_arriver_id,
            etape.mission_id            AS mission_id
        FROM etape
        WHERE id_etape = %s;
    '''
    args = (etape_id,)
    mycursor.execute(sql, args)
    etape = mycursor.fetchone()

    mycursor = get_db().cursor()
    sql = '''
        SELECT
            id_transport AS id,
            nom_transport AS nom
        FROM transport;
    '''

    mycursor.execute(sql)
    transports = mycursor.fetchall()
    sql = '''
        SELECT
            id_lieu AS id,
            nom_lieu AS nom
        FROM lieu;
    '''

    mycursor.execute(sql)
    lieux = mycursor.fetchall()
    sql = '''
        SELECT
            id_mission AS id,
            libelle_mission AS libelle
        FROM mission;
    '''
    mycursor.execute(sql)
    missions = mycursor.fetchall()

    message = f"étape selectionner: {etape}"
    print(message)
    flash(message, 'alert-success')
    return render_template(
        ETAPE_EDIT_PAGE,
        etape=etape,
        transports=transports,
        lieux=lieux,
        missions=missions
    )


@app.route(ETAPE_EDIT_ROUTE, methods=["POST"])
def valid_edit_etape():
    """
    validation (soumission) du formulaire pour modifier une etape
    """
    etape_id = request.form.get('id')
    num_ordre = request.form.get('num_ordre') or None
    distance_km = request.form.get('distance_km') or None
    transport_id = request.form.get('transport_id')
    date_debut = request.form.get('date_debut') or None
    lieu_depart_id = request.form.get('lieu_depart_id')
    date_fin = request.form.get('date_fin') or None
    lieu_arriver_id = request.form.get('lieu_arriver_id')
    mission_id = request.form.get('mission_id')

    if etape_id is None or not etape_id.isnumeric():
        message = f"etape_id({etape_id}) n'est pas un entier"
        print(message)
        flash(message, 'alert-error')
        return redirect(ETAPE_SHOW_ROUTE)

    if date_debut and date_fin and date_fin < date_debut:
        message = (
            "La date de début doit être égale ou antérieur à la date de fin."
        )
        print(message)
        flash(message, "alert-warning")
        return redirect(ETAPE_SHOW_ROUTE)

    mycursor = get_db().cursor()
    sql = '''
        SELECT *
        FROM etape
        WHERE num_ordre = %s AND mission_id = %s AND id_etape <> %s
        LIMIT 1;
    '''
    args = (num_ordre, mission_id, etape_id)
    mycursor.execute(sql, args)
    etape_existante = mycursor.fetchone()

    if etape_existante:
        message = (
            f"Le numéro d'ordre {num_ordre} "
            "existe déjà dans cette mission."
        )
        print(message)
        flash(
            message,
            'alert-danger'
        )
        return redirect(f"{ETAPE_EDIT_ROUTE}?id={etape_id}")

    sql = '''
        UPDATE etape SET
            num_ordre = %s,
            distance_km = %s,
            transport_id = %s,
            date_debut = %s,
            lieu_id = %s,
            date_fin = %s,
            lieu_1_id = %s,
            mission_id = %s
        WHERE id_etape = %s;
    '''
    args = (
        num_ordre,
        distance_km,
        transport_id,
        date_debut,
        lieu_depart_id,
        date_fin,
        lieu_arriver_id,
        mission_id,
        etape_id
    )
    mycursor.execute(sql, args)
    get_db().commit()

    message = (
        f"modification de l'étape d'id: {etape_id} - n°: {num_ordre} "
        f"- distance en km: {distance_km} - id de transport: {transport_id} "
        f"- date de début: {date_debut} "
        f"- id de lieu de départ: {lieu_depart_id} "
        f"- date de fin: {date_fin} - id de lieu d'arriver: {lieu_arriver_id} "
        f"- id de mission: {mission_id} "
    )
    print(message)
    flash(message, 'alert-success')
    return redirect(ETAPE_SHOW_ROUTE)


@app.route(ETAPE_DELETE_ROUTE, methods=["GET"])
def delete_etape():
    etape_id = request.args.get('id')

    if etape_id is None or not etape_id.isnumeric():
        message = f"etape_id({etape_id}) n'est pas un entier"
        print(message)
        flash(message, 'alert-error')
        return redirect(ETAPE_SHOW_ROUTE)

    mycursor = get_db().cursor()
    sql = '''
        SELECT mission_id
        FROM etape
        WHERE id_etape = %s;
    '''
    mycursor.execute(sql, (etape_id,))
    etape = mycursor.fetchone()

    if etape is None:
        message = f"étape d'id: {etape_id} introuvable"
        print(message)
        flash(message, 'alert-error')
        return redirect(ETAPE_SHOW_ROUTE)

    mission_id = etape['mission_id']

    sql = '''
        DELETE FROM etape
        WHERE id_etape=%s;
    '''
    args = (etape_id,)
    mycursor.execute(sql, args)

    sql = '''
        UPDATE mission
        SET nbr_etape = nbr_etape - 1
        WHERE id_mission = %s;
    '''
    mycursor.execute(sql, (mission_id,))
    get_db().commit()

    message = f"Suppression de l\'étape d\'id: {etape_id}"
    print(message)
    flash(message, 'alert-warning')
    return redirect(ETAPE_SHOW_ROUTE)


def select_etape_options():
    mycursor = get_db().cursor()
    mycursor.execute('''
        SELECT id_mission, libelle_mission
        FROM mission
        ORDER BY id_mission;
    ''')
    missions = mycursor.fetchall()

    mycursor.execute('''
        SELECT id_transport, nom_transport
        FROM transport
        ORDER BY nom_transport;
    ''')
    transports = mycursor.fetchall()

    mycursor.execute('''
        SELECT id_lieu, nom_lieu
        FROM lieu
        ORDER BY nom_lieu;
    ''')
    lieux = mycursor.fetchall()

    return missions, transports, lieux


@app.route(ETAPE_ETAT_ROUTE, methods=["GET"])
def etat_etape():
    missions, transports, lieux = select_etape_options()
    filters = {
        'mission_id': '',
        'date_debut': '',
        'date_fin': '',
        'transport_id': '',
        'lieu_id': '',
        'lieu_1_id': '',
    }
    return render_template(
        ETAPE_ETAT_PAGE,
        etapes=[],
        bilan=None,
        missions=missions,
        transports=transports,
        lieux=lieux,
        filters=filters,
        rapport_demande=False,
    )


def select_etape_rapport(filters):
    params = (
        filters['mission_id'], filters['mission_id'],
        filters['date_debut'], filters['date_debut'],
        filters['date_fin'], filters['date_fin'],
        filters['transport_id'], filters['transport_id'],
        filters['lieu_id'], filters['lieu_id'],
        filters['lieu_1_id'], filters['lieu_1_id']
    )
    mycursor = get_db().cursor()
    sql = '''
        SELECT
            etape.id_etape,
            etape.num_ordre,
            etape.distance_km,
            etape.date_debut,
            etape.date_fin,
            etape.transport_id,
            transport.nom_transport,
            etape.lieu_id,
            lieu_depart.nom_lieu AS nom_lieu_depart,
            etape.lieu_1_id,
            lieu_arrivee.nom_lieu  AS nom_lieu_arrivee,
            etape.mission_id,
            mission.libelle_mission
        FROM etape
        INNER JOIN transport
            ON transport.id_transport = etape.transport_id
        INNER JOIN lieu AS lieu_depart
            ON lieu_depart.id_lieu = etape.lieu_id
        INNER JOIN lieu AS lieu_arrivee
            ON lieu_arrivee.id_lieu = etape.lieu_1_id
        INNER JOIN mission
            ON mission.id_mission = etape.mission_id
        WHERE (%s = '' OR etape.mission_id = %s)
            AND (%s = '' OR DATE(etape.date_debut) >= NULLIF(%s, ''))
            AND (%s = '' OR DATE(etape.date_fin) <= NULLIF(%s, ''))
            AND (%s = '' OR etape.transport_id = %s)
            AND (%s = '' OR etape.lieu_id = %s)
            AND (%s = '' OR etape.lieu_1_id = %s)
        ORDER BY etape.date_debut, etape.num_ordre, etape.id_etape;
    '''
    mycursor.execute(sql, params)
    etapes = mycursor.fetchall()

    sql = '''
        SELECT
            IFNULL(SUM(etape.distance_km), 0) AS distance_totale,
            COUNT(etape.id_etape) AS nombre_etapes,
            AVG(etape.distance_km) AS distance_moyenne,
            IFNULL(
                SUM(TIMESTAMPDIFF(SECOND, etape.date_debut, etape.date_fin)),
                0
            ) AS duree_totale_secondes
        FROM etape
        WHERE (%s = '' OR etape.mission_id = %s)
            AND (%s = '' OR DATE(etape.date_debut) >= NULLIF(%s, ''))
            AND (%s = '' OR DATE(etape.date_fin) <= NULLIF(%s, ''))
            AND (%s = '' OR etape.transport_id = %s)
            AND (%s = '' OR etape.lieu_id = %s)
            AND (%s = '' OR etape.lieu_1_id = %s);
    '''
    mycursor.execute(sql, params)
    bilan = mycursor.fetchone()

    return etapes, bilan


@app.route(ETAPE_ETAT_ROUTE, methods=["POST"])
def valid_etat_etape():
    missions, transports, lieux = select_etape_options()
    mission_id = request.form.get('mission_id', '').strip()
    date_debut = request.form.get('date_debut', '').strip()
    date_fin = request.form.get('date_fin', '').strip()
    transport_id = request.form.get('transport_id', '').strip()
    lieu_id = request.form.get('lieu_id', '').strip()
    lieu_1_id = request.form.get('lieu_1_id', '').strip()
    message = (
        f"mission_id: {mission_id}, date_debut: {date_debut}, "
        f"date_fin: {date_fin}, transport_id: {transport_id}, "
        f"lieu_id: {lieu_id}, lieu_1_id: {lieu_1_id}"
    )
    flash(message, 'alert-info')

    filters = {
        'mission_id': mission_id,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'transport_id': transport_id,
        'lieu_id': lieu_id,
        'lieu_1_id': lieu_1_id,
    }
    filters_valid = (
        date_debut == '' or date_fin == '' or date_debut <= date_fin
    )
    etapes = []
    bilan = None

    if filters_valid:
        etapes, bilan = select_etape_rapport(filters)
    else:
        flash(
            "La date de début doit précéder la date de fin.", 'alert-warning'
        )

    return render_template(
        ETAPE_ETAT_PAGE,
        etapes=etapes,
        bilan=bilan,
        missions=missions,
        transports=transports,
        lieux=lieux,
        filters=filters,
        filters_valid=filters_valid,
        rapport_demande=True,
    )


# ==============================================================================
#  lieu - BAUDON--RIGAL Marius
# ==============================================================================


LIEU_SHOW_ROUTE = '/lieu/show'
LIEU_SHOW_PAGE = 'lieu/show_lieu.html'
LIEU_ADD_ROUTE = '/lieu/add'
LIEU_ADD_PAGE = 'lieu/add_lieu.html'
LIEU_EDIT_ROUTE = '/lieu/edit'
LIEU_EDIT_PAGE = 'lieu/edit_lieu.html'
LIEU_DELETE_ROUTE = '/lieu/delete'
LIEU_ETAT_ROUTE = '/lieu/etat'
LIEU_ETAT_PAGE = 'lieu/etat_lieu.html'


@app.route('/')
@app.route(LIEU_SHOW_ROUTE)
def show_lieu():
    mycursor = get_db().cursor()
    sql = '''
          SELECT lieu.id_lieu
                , lieu.nom_lieu
                , lieu.adresse
                , lieu.surface_m2
                , lieu.type_lieu_id
                , type_lieu.libelle_type_lieu
           FROM lieu
           INNER JOIN type_lieu ON type_lieu.id_type_lieu = lieu.type_lieu_id
           ORDER BY lieu.nom_lieu;
          '''
    mycursor.execute(sql)
    liste_lieus = mycursor.fetchall()
    return render_template(LIEU_SHOW_PAGE, lieus=liste_lieus)


def parse_optional_id(value):
    return int(value) if value.isdecimal() and int(value) > 0 else None


def parse_optional_surface(value):
    return (
        float(value)
        if value.replace('.', '', 1).isdecimal()
        else None
    )


def render_etat_lieu(
    filters,
    rapport_demande=False,
    rapport_valide=False,
    bilan=None,
    repartition_types=None,
    lieux=None,
    lieu_surface_max=None,
):
    cursor = get_db().cursor()
    cursor.execute('''
        SELECT id_type_lieu, libelle_type_lieu
        FROM type_lieu
        ORDER BY libelle_type_lieu;
    ''')
    type_lieus = cursor.fetchall()
    cursor.execute('''
        SELECT id_mission, libelle_mission
        FROM mission
        ORDER BY libelle_mission;
    ''')
    missions = cursor.fetchall()

    return render_template(
        LIEU_ETAT_PAGE,
        type_lieus=type_lieus,
        missions=missions,
        filters=filters,
        rapport_demande=rapport_demande,
        rapport_valide=rapport_valide,
        bilan=bilan,
        repartition_types=repartition_types or [],
        lieux=lieux or [],
        lieu_surface_max=lieu_surface_max,
    )


@app.route(LIEU_ETAT_ROUTE, methods=['GET'])
def etat_lieu():
    filters = {
        'id_type_lieu': '',
        'nom_lieu': '',
        'surface_min': '',
        'surface_max': '',
        'id_mission': '',
    }
    return render_etat_lieu(filters)


@app.route(LIEU_ETAT_ROUTE, methods=['POST'])
def valid_etat_lieu():
    filters = {
        'id_type_lieu': request.form.get('id_type_lieu', '').strip(),
        'nom_lieu': request.form.get('nom_lieu', '').strip(),
        'surface_min': request.form.get('surface_min', '').strip(),
        'surface_max': request.form.get('surface_max', '').strip(),
        'id_mission': request.form.get('id_mission', '').strip(),
    }
    erreurs = []
    id_type_lieu = parse_optional_id(filters['id_type_lieu'])
    id_mission = parse_optional_id(filters['id_mission'])
    if (
        filters['id_type_lieu'] and id_type_lieu is None
    ) or (
        filters['id_mission'] and id_mission is None
    ):
        erreurs.append(
            "Le type de lieu ou la mission sélectionnée est invalide."
        )

    surface_min = parse_optional_surface(filters['surface_min'])
    surface_max = parse_optional_surface(filters['surface_max'])
    if (
        filters['surface_min'] and surface_min is None
    ) or (
        filters['surface_max'] and surface_max is None
    ):
        erreurs.append(
            "Les superficies doivent être des nombres positifs ou nuls."
        )

    if (
        surface_min is not None
        and surface_max is not None
        and surface_min > surface_max
    ):
        erreurs.append(
            "La surface minimale ne peut pas dépasser la surface maximale."
        )

    if erreurs:
        flash(' '.join(erreurs), 'alert-danger')
        return render_etat_lieu(
            filters,
            rapport_demande=True,
            rapport_valide=False,
        )

    where_sql = '''
        WHERE (%s IS NULL OR l.type_lieu_id = %s)
          AND (%s = '' OR l.nom_lieu LIKE %s)
          AND (%s IS NULL OR l.surface_m2 >= %s)
          AND (%s IS NULL OR l.surface_m2 <= %s)
          AND (
              %s IS NULL OR EXISTS (
                  SELECT 1
                  FROM etape e
                  WHERE (e.lieu_id = l.id_lieu OR e.lieu_1_id = l.id_lieu)
                    AND e.mission_id = %s
              )
          )
    '''
    filtres_lieu = (
        id_type_lieu, id_type_lieu,
        filters['nom_lieu'], f"%{filters['nom_lieu']}%",
        surface_min, surface_min,
        surface_max, surface_max,
        id_mission, id_mission,
    )
    mission_join = ' AND (%s IS NULL OR e.mission_id = %s)'
    mission_params = (id_mission, id_mission)
    cursor = get_db().cursor()

    cursor.execute('''
        SELECT COUNT(l.id_lieu) AS nombre_lieux,
               AVG(l.surface_m2) AS surface_moyenne,
               MAX(l.surface_m2) AS surface_max
        FROM lieu l
        ''' + where_sql + ';', filtres_lieu)
    bilan = cursor.fetchone()

    cursor.execute('''
        SELECT t.libelle_type_lieu, COUNT(l.id_lieu) AS nombre_lieux
        FROM lieu l
        INNER JOIN type_lieu t ON t.id_type_lieu = l.type_lieu_id
        ''' + where_sql + '''
        GROUP BY t.id_type_lieu, t.libelle_type_lieu
        ORDER BY t.libelle_type_lieu;
    ''', filtres_lieu)
    repartition_types = cursor.fetchall()

    sql_lieux = (
        '''
        SELECT l.id_lieu, l.nom_lieu, l.adresse, l.surface_m2,
               t.libelle_type_lieu,
               COUNT(DISTINCT e.id_etape) AS nombre_etapes
        FROM lieu l
        INNER JOIN type_lieu t ON t.id_type_lieu = l.type_lieu_id
        LEFT JOIN etape e
            ON (e.lieu_id = l.id_lieu OR e.lieu_1_id = l.id_lieu)
        '''
        + mission_join
        + where_sql
        + '''
        GROUP BY l.id_lieu, l.nom_lieu, l.adresse, l.surface_m2,
                 t.libelle_type_lieu
        ORDER BY l.nom_lieu;
        '''
    )
    cursor.execute(sql_lieux, mission_params + filtres_lieu)
    lieux = cursor.fetchall()

    lieu_surface_max = max(
        lieux,
        key=lambda lieu: float(lieu['surface_m2']),
        default=None,
    )
    return render_etat_lieu(
        filters,
        rapport_demande=True,
        rapport_valide=True,
        bilan=bilan,
        repartition_types=repartition_types,
        lieux=lieux,
        lieu_surface_max=lieu_surface_max,
    )


@app.route(LIEU_ADD_ROUTE, methods=['GET'])
def add_lieu():
    mycursor = get_db().cursor()
    sql = '''
          SELECT id_type_lieu AS id, libelle_type_lieu AS libelle
          FROM type_lieu
          ORDER BY libelle_type_lieu;
          '''
    mycursor.execute(sql)
    liste_type_lieus = mycursor.fetchall()
    return render_template(LIEU_ADD_PAGE, type_lieus=liste_type_lieus)


@app.route(LIEU_ADD_ROUTE, methods=['POST'])
def valid_add_lieu():
    nom = request.form.get('nom', '').strip()
    adresse = request.form.get('adresse', '').strip()
    surface_m2 = request.form.get('surface_m2', '').strip()
    id_type_lieu = request.form.get('id_type_lieu', '')

    mycursor = get_db().cursor()
    tuple_insert = (nom, adresse, surface_m2, id_type_lieu)
    sql = '''
          INSERT INTO lieu (nom_lieu, adresse, surface_m2, type_lieu_id)
          VALUES (%s, %s, %s, %s);
          '''
    mycursor.execute(sql, tuple_insert)
    get_db().commit()
    flash("Lieu ajouté avec succès.", "alert-success")

    return redirect(LIEU_SHOW_ROUTE)


@app.route(LIEU_DELETE_ROUTE)
def delete_lieu():
    id = request.args.get('id')

    mycursor = get_db().cursor()
    mycursor.execute(
        '''
        SELECT COUNT(*) AS nombre_etapes
        FROM etape
        WHERE lieu_id = %s OR lieu_1_id = %s;
        ''',
        (id, id),
    )
    nombre_etapes = mycursor.fetchone()['nombre_etapes']

    if nombre_etapes > 0:
        flash(
            "Impossible de supprimer ce lieu : il est utilisé dans une "
            "ou plusieurs étapes. Supprimez ou modifiez d'abord les étapes "
            "associées.",
            "alert-danger",
        )
        return redirect(LIEU_SHOW_ROUTE)

    tuple_delete = (id,)
    sql = '''
          DELETE FROM lieu
          WHERE id_lieu = %s;
          '''
    mycursor.execute(sql, tuple_delete)
    get_db().commit()

    flash("Lieu supprimé avec succès.", "alert-warning")

    return redirect(LIEU_SHOW_ROUTE)


@app.route(LIEU_EDIT_ROUTE, methods=['GET'])
def edit_lieu():
    id = request.args.get('id')

    mycursor = get_db().cursor()
    tuple_edit = (id,)
    sql = '''
          SELECT lieu.id_lieu AS id,
                 lieu.nom_lieu AS nom,
                 lieu.adresse AS adresse,
                 lieu.surface_m2 AS surface_m2,
                 lieu.type_lieu_id AS type_lieu_id
          FROM lieu
          WHERE lieu.id_lieu = %s;
          '''

    mycursor.execute(sql, tuple_edit)
    lieu = mycursor.fetchone()

    sql = '''
          SELECT id_type_lieu AS id, libelle_type_lieu AS libelle
          FROM type_lieu
          ORDER BY libelle_type_lieu;
          '''
    mycursor.execute(sql)
    liste_type_lieus = mycursor.fetchall()
    return render_template(
        LIEU_EDIT_PAGE,
        lieu=lieu,
        type_lieus=liste_type_lieus,
    )


@app.route(LIEU_EDIT_ROUTE, methods=['POST'])
def valid_edit_lieu():
    id = request.form.get('id', '')
    nom = request.form.get('nom', '').strip()
    adresse = request.form.get('adresse', '').strip()
    surface_m2 = request.form.get('surface_m2', '').strip()
    id_type_lieu = request.form.get('id_type_lieu', '')

    tuple_insert = (nom, adresse, surface_m2, id_type_lieu, id)
    mycursor = get_db().cursor()
    sql = '''
           UPDATE lieu
           SET nom_lieu       = %s,
               adresse        = %s,
               surface_m2     = %s,
               type_lieu_id   = %s
           WHERE id_lieu = %s;
           '''
    mycursor.execute(sql, tuple_insert)
    get_db().commit()
    message = f"Lieu '{nom}' modifié avec succès."
    flash(message, "alert-success")
    return redirect(LIEU_SHOW_ROUTE)


if __name__ == '__main__':
    app.run(debug=True, port=5000)

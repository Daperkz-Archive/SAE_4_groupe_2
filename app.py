from flask import Flask, g, render_template, flash, redirect, request
import pymysql.cursors


app = Flask(__name__)
app.secret_key = 'une cle(token) : grain de sel(any random string)'
app.config["TEMPLATES_AUTO_RELOAD"] = True


def get_db():
    if 'db' not in g:
        g.db = pymysql.connect(
            host="localhost",
            user="aconchin",
            password="secret",
            database="BDD_aconchin",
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


@app.route('/agent/show', methods=["GET"])
def agent_show():
    return render_template('agent/show_agent.html')


# ==============================================================================
#  mission - BEN AHMED Louay
# ==============================================================================


@app.route('/mission/show', methods=["GET"])
def mission_show():
    return render_template('mission/show_mission.html')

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
    num_ordre: str | None = request.form.get('num_ordre') or None
    distance_km: str | None = request.form.get('distance_km') or None
    transport_id: str | None = request.form.get('transport_id')
    date_debut: str | None = request.form.get('date_debut') or None
    lieu_depart_id: str | None = request.form.get('lieu_depart_id')
    date_fin: str | None = request.form.get('date_fin') or None
    lieu_arriver_id: str | None = request.form.get('lieu_arriver_id')
    mission_id: str | None = request.form.get('mission_id')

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
    get_db().commit()

    message: str = (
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
    message: str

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
    etape_id: str | None = request.form.get('id')
    num_ordre: str | None = request.form.get('num_ordre') or None
    distance_km: str | None = request.form.get('distance_km') or None
    transport_id: str | None = request.form.get('transport_id')
    date_debut: str | None = request.form.get('date_debut') or None
    lieu_depart_id: str | None = request.form.get('lieu_depart_id')
    date_fin: str | None = request.form.get('date_fin') or None
    lieu_arriver_id: str | None = request.form.get('lieu_arriver_id')
    mission_id: str | None = request.form.get('mission_id')

    if etape_id is None or not etape_id.isnumeric():
        message = f"etape_id({etape_id}) n'est pas un entier"
        print(message)
        flash(message, 'alert-error')
        return redirect(ETAPE_SHOW_ROUTE)

    if (num_ordre is not None and num_ordre.isnumeric()
            and int(num_ordre) < 1):
        message = "veuillez entrez une valeur supérieur à 1 pour num_ordre."
        print(message)
        flash(message, "alert-warning")
        return redirect(f"{ETAPE_EDIT_ROUTE}?id={etape_id}")

    if (distance_km is not None and distance_km.isnumeric() and
            int(distance_km) < 1):
        message = "veuillez entrez une valeur supérieur à 0 pour distance_km."
        print(message)
        flash(message, "alert-warning")
        return redirect(f"{ETAPE_EDIT_ROUTE}?id={etape_id}")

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

    message: str = (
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

    mycursor = get_db().cursor()
    sql = '''
        DELETE FROM etape
        WHERE id_etape=%s;
    '''
    args = (etape_id,)
    mycursor.execute(sql, args)
    get_db().commit()

    message = f"Suppression de l\'étape d\'id: {etape_id}"
    print(message)
    flash(message, 'alert-warning')
    return redirect(ETAPE_SHOW_ROUTE)


# ==============================================================================
#  lieu - BAUDON--RIGAL Marius
# ==============================================================================


@app.route('/lieu/show', methods=["GET"])
def lieu_show():
    return render_template('lieu/show_lieu.html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)

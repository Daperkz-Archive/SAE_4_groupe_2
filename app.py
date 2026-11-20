from flask import Flask, g, render_template  # , flash, redirect, request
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


@app.route('/agent/show', methods=["GET"])
def agent_show():
    return render_template('agent/show_agent.html')


@app.route('/mission/show', methods=["GET"])
def mission_show():
    return render_template('mission/show_mission.html')


@app.route('/etape/show', methods=["GET"])
def etape_show():
    mycursor = get_db().cursor()
    sql = '''
        SELECT etape.id_etape           AS id,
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
    return render_template('etape/show_etape.html', etapes=liste_etapes)


@app.route('/lieu/show', methods=["GET"])
def lieu_show():
    return render_template('lieu/show_lieu.html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)

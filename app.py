from flask import Flask, request, render_template, redirect, flash, session, g
import pymysql.cursors


app = Flask(__name__)
app.secret_key = 'une cle(token) : grain de sel(any random string)'
app.config["TEMPLATES_AUTO_RELOAD"] = True

def get_db():
    if 'db' not in g:
        g.db =  pymysql.connect(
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
        modes = result['Value'].split(',')
        if 'ONLY_FULL_GROUP_BY' not in modes:
            #print('MySQL : il manque le mode ONLY_FULL_GROUP_BY')
            cursor.execute("SET sql_mode=(SELECT CONCAT(@@sql_mode, ',ONLY_FULL_GROUP_BY'))")
            db.commit()
        else:
            print("MySQL : mode ONLY_FULL_GROUP_BY ok")
    cursor.execute("SHOW VARIABLES LIKE 'lower_case_table_names'")
    result = cursor.fetchone()
    if result:
        if result['Value'] != 0:
            #print('MySQL : valeur de la variable globale lower_case_table_names différente de 0')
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
    return render_template('agent/agent_show.html')


@app.route('/mission/show', methods=["GET"])
def mission_show():
    return render_template('mission/mission_show.html')


@app.route('/etape/show', methods=["GET"])
def etape_show():
    return render_template('etape/etape_show.html')


@app.route('/lieu/show', methods=["GET"])
def lieu_show():
    return render_template('lieu/lieu_show.html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)

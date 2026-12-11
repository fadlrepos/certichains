# --- Imports: the tools the application needs ---
import os                                  # read environment variables (e.g. REDIS_HOST)
import socket                              # know the machine name (the Pod name)
from datetime import date, datetime        # get the current year, the date and the time

import redis                               # library to talk to the Redis database
from flask import Flask, redirect, render_template, request, url_for  # the Flask tools

# --- Create the application and connect to Redis ---
app = Flask(__name__)                      # creates the Flask web application
# [MVC] MODEL: the connection to Redis and all the db.* calls (incr, hset, lpush, lrange, hgetall)
db = redis.Redis(                          # prepares the connection to Redis
    host=os.getenv("REDIS_HOST", "localhost"),  # Redis address: the REDIS_HOST variable, otherwise "localhost"
    port=6379,                             # standard Redis port
    decode_responses=True,                 # return readable text instead of raw bytes
    socket_connect_timeout=1,              # give up after 1 second if Redis does not answer
)


# --- Information shown at the bottom of every page ---
@app.context_processor
def infos():
    return {"version": os.getenv("APP_VERSION", "dev"), "machine": socket.gethostname()}


# [MVC] CONTROLLER: each function under @app.route receives a request and decides what to do
# [MVC] VIEW: render_template fills a file from templates/ and returns the HTML page

# --- Home page ---
@app.route("/")                            # address: http://localhost:5000/
def accueil():
    return redirect(url_for("liste"))      # sends straight to the list of certificates


# --- Issue a certificate ---
@app.route("/emettre", methods=["GET", "POST"])  # GET = show the form, POST = submit it
def emettre():
    if request.method == "POST":           # the form has just been submitted
        numero = db.incr("compteur:attestations")             # +1 to the counter in Redis (1, 2, 3...)
        identifiant = f"CC-{date.today().year}-{numero:04d}"  # builds the ID, e.g. CC-2026-0001
        db.hset(f"attestation:{identifiant}", mapping={       # saves the certificate in Redis
            "identifiant": identifiant,                       # its unique ID
            "nom": request.form["nom"],                       # the name typed in the form
            "formation": request.form["formation"],           # the course taken
            "date_fin": request.form["date_fin"],             # the course end date
            "mention": request.form["mention"],               # the chosen grade
            "emise_le": datetime.now().strftime("%d/%m/%Y %H:%M"),  # date and time of issue
        })
        db.lpush("attestations", identifiant)  # adds the ID at the head of the list
        return redirect(url_for("liste"))      # then shows the list
    return render_template("emettre.html")     # otherwise (GET): shows the empty form


# --- List of certificates ---
@app.route("/attestations")                # address: http://localhost:5000/attestations
def liste():
    identifiants = db.lrange("attestations", 0, -1)  # gets all the IDs (most recent first)
    attestations = [db.hgetall(f"attestation:{i}") for i in identifiants]  # reads the details of each one
    return render_template("attestations.html", attestations=attestations)  # shows them in the page


# --- Verify a certificate (public page) ---
@app.route("/verifier/<identifiant>")      # address: http://localhost:5000/verifier/CC-2026-0001
def verifier(identifiant):
    attestation = db.hgetall(f"attestation:{identifiant}")  # looks for the certificate in Redis ({} if missing)
    if not attestation:                                      # nothing found
        return render_template("verifier.html", identifiant=identifiant, attestation=None), 404
    return render_template("verifier.html", identifiant=identifiant, attestation=attestation)


# --- Health check (used by Kubernetes in Lab 2) ---
@app.route("/health")                      # address: http://localhost:5000/health
def health():
    return {"status": "ok"}                # answers "ok" as long as the application is running


# --- If Redis cannot be reached ---
@app.errorhandler(redis.exceptions.ConnectionError)  # runs as soon as a connection to Redis fails
def redis_indisponible(erreur):
    return render_template("erreur.html"), 503       # error page + code 503 (service unavailable)

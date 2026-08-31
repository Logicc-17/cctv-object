import logging

from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory

import config
import face_db

logger = logging.getLogger(__name__)


def create_app():
    app = Flask(__name__)

    @app.route("/")
    def index():
        people = face_db.get_all_people()
        events = face_db.get_events(limit=30)
        return render_template("index.html", people=people, events=events)

    @app.route("/assign_name", methods=["POST"])
    def assign_name():
        person_id = request.form.get("person_id", type=int)
        name = request.form.get("name", "").strip()
        if person_id and name:
            face_db.update_person_name(person_id, name)
            logger.info("Assigned name '%s' to person ID %d", name, person_id)
        return redirect(url_for("index"))

    @app.route("/delete/<int:person_id>", methods=["POST"])
    def delete_person(person_id):
        face_db.delete_person(person_id)
        logger.info("Deleted person ID %d", person_id)
        return redirect(url_for("index"))

    @app.route("/events/<int:person_id>")
    def person_events(person_id):
        person = face_db.get_person(person_id)
        events = face_db.get_events(person_id=person_id, limit=50)
        return render_template("index.html", people=face_db.get_all_people(), events=events, selected_person=person)

    @app.route("/snapshots/<path:filename>")
    def serve_snapshot(filename):
        return send_from_directory(config.SNAPSHOTS_DIR, filename)

    @app.route("/api/people")
    def api_people():
        people = face_db.get_all_people()
        return jsonify([dict(p) for p in people])

    @app.route("/api/events")
    def api_events():
        person_id = request.args.get("person_id", type=int)
        limit = request.args.get("limit", 50, type=int)
        events = face_db.get_events(person_id=person_id, limit=limit)
        return jsonify([dict(e) for e in events])

    return app


if __name__ == "__main__":
    face_db.init_db()
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)

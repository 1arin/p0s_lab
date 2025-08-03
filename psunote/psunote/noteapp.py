import flask

import models
import forms

app = flask.Flask(__name__)
app.config["SECRET_KEY"] = "This is secret key"
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://coe:CoEpasswd@localhost:5432/coedb"

models.init_app(app)

@app.route("/")
def index():
    db = models.db
    notes = db.session.execute(
        db.select(models.Note).order_by(models.Note.title)
    ).scalars()
    return flask.render_template("index.html", notes=notes)

@app.route("/notes/create", methods=["GET", "POST"])
def notes_create():
    form = forms.NoteForm()
    db = models.db
    form.tags.data = form.tags.data or []

    if not form.validate_on_submit():
        return flask.render_template("notes-create.html", form=form)

    note = models.Note()
    form.populate_obj(note)
    note.tags = []

    for tag_name in form.tags.data:
        tag = db.session.execute(db.select(models.Tag).where(models.Tag.name == tag_name)).scalars().first()
        if not tag:
            tag = models.Tag(name=tag_name)
            db.session.add(tag)
        note.tags.append(tag)

    db.session.add(note)
    db.session.commit()

    return flask.redirect(flask.url_for("index"))

@app.route("/notes/<int:note_id>/edit", methods=["GET", "POST"])
def notes_edit(note_id):
    db = models.db
    note = db.get_or_404(models.Note, note_id)
    form = forms.NoteForm(obj=note)

    if flask.request.method == "POST" and form.validate_on_submit():
        # อย่าใช้ form.populate_obj(note) เพราะ form.tags เป็น list[str]
        note.title = form.title.data
        note.description = form.description.data
        note.tags = []

        for tag_name in form.tags.data:
            tag = db.session.execute(
                db.select(models.Tag).where(models.Tag.name == tag_name)
            ).scalars().first()
            if not tag:
                tag = models.Tag(name=tag_name)
                db.session.add(tag)
            note.tags.append(tag)

        db.session.commit()
        return flask.redirect(flask.url_for("index"))

    form.tags.data = [t.name for t in note.tags]
    return flask.render_template("notes-create.html", form=form)


@app.route("/notes/<int:note_id>/delete", methods=["POST"])
def notes_delete(note_id):
    db = models.db
    note = db.get_or_404(models.Note, note_id)
    db.session.delete(note)
    db.session.commit()
    return flask.redirect(flask.url_for("index"))

@app.route("/tags/<tag_name>")
def tags_view(tag_name):
    db = models.db
    tag = db.session.execute(
        db.select(models.Tag).where(models.Tag.name == tag_name)
    ).scalars().first()
    notes = db.session.execute(
        db.select(models.Note).where(models.Note.tags.any(id=tag.id))
    ).scalars()
    return flask.render_template("tags-view.html", tag_name=tag_name, notes=notes)

@app.route("/tags/<tag_name>/edit", methods=["GET", "POST"])
def tags_edit(tag_name):
    db = models.db
    tag = db.session.execute(
        db.select(models.Tag).where(models.Tag.name == tag_name)
    ).scalars().first()
    if not tag:
        flask.abort(404)
    form = forms.TagForm(obj=tag)
    if flask.request.method == "POST" and form.validate_on_submit():
        tag.name = form.name.data
        db.session.commit()
        return flask.redirect(flask.url_for("tags_view", tag_name=tag.name))
    form.name.data = tag.name
    return flask.render_template("tag-edit.html", form=form, tag_name=tag.name)

@app.route("/tags/<tag_name>/delete", methods=["POST"])
def tags_delete(tag_name):
    db = models.db
    tag = db.session.execute(
        db.select(models.Tag).where(models.Tag.name == tag_name)
    ).scalars().first()
    if tag:
        db.session.delete(tag)
        db.session.commit()
    return flask.redirect(flask.url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
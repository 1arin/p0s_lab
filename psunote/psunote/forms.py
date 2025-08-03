from wtforms_sqlalchemy.orm import model_form
from flask_wtf import FlaskForm
from wtforms import Field, widgets

import models

class TagListField(Field):
    widget = widgets.TextInput()

    def __init__(self, label="", validators=None, remove_duplicates=True, **kwargs):
        super().__init__(label, validators, **kwargs)
        self.remove_duplicates = remove_duplicates
        self.data = []

    def process_formdata(self, valuelist):
        data = []
        if valuelist:
            data = [x.strip() for x in valuelist[0].split(",")]
        self.data = list(dict.fromkeys(data)) if self.remove_duplicates else data

    def _value(self):
        return ", ".join(self.data) if self.data else ""

BaseNoteForm = model_form(
    models.Note,
    base_class=FlaskForm,
    exclude=["created_date", "updated_date"],
    db_session=models.db.session,
)

class NoteForm(BaseNoteForm):
    tags = TagListField("Tag")

class TagForm(FlaskForm):
    name = Field("Tag Name", widget=widgets.TextInput())
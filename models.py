from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

db= SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False)
    # Projects where this user is the designer
    designed_projects = db.relationship(
        'Project',
        backref='designer',
        foreign_keys='Project.designer_id',
        lazy='dynamic'
    )

    # Projects where this user is the marketeer
    marketed_projects = db.relationship(
        'Project',
        backref='marketeer',
        foreign_keys='Project.marketeer_id',
        lazy='dynamic'
    )

    # Projects where this user is the client
    client_projects = db.relationship(
        'Project',
        backref='client',
        foreign_keys='Project.client_id',
        lazy='dynamic'
    )
class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    campaign_name = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    generated_slogan = db.Column(db.Text)
    image_url = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    marketeer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    client_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    designer_id=db.Column(db.Integer,db.ForeignKey('user.id'))
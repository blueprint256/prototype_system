from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash,check_password_hash
db= SQLAlchemy()

class User(UserMixin,db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False,default="system")
    password_hash=db.Column(db.String(300))
    create_password=db.Column(db.Boolean,default=False)
    def set_password(self,password):
        self.password_hash=generate_password_hash(password)

    def check_password(self,password):
        return check_password_hash(self.password_hash,password)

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


# Project model
class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    campaign_name = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    suggested_slogan=db.Column(db.Text,nullable=True)
    img_design=db.Column(db.Text,nullable=True)
    generated_slogan = db.Column(db.Text,nullable=True)
    image_url = db.Column(db.Text,nullable=True)
    status = db.Column(db.String(20),default ="pending") #["in progress", "finished"]
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'),nullable=True)
    marketeer_id = db.Column(db.Integer, db.ForeignKey('user.id'),nullable=True)
    client_id = db.Column(db.Integer, db.ForeignKey('user.id'),nullable=True)
    designer_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=True)
from flask import Flask, render_template, flash, redirect,url_for
from models import db
from dotenv import load_dotenv
import os
import psycopg2
from models import User,Project
from forms import UserForm,LoginForm,SignUpForm,FeedbackForm ,ProjectForm

load_dotenv()
app = Flask(__name__)

app.config["SECRET_KEY"]=os.getenv("APP_SECRET")
app.config["SQLALCHEMY_DATABASE_URI"]=os.getenv("DATABASE_URI")

db.init_app(app)

@app.route("/")
def index():
    projects = Project.query.all()
    return render_template('index.html', projects=projects)


@app.route('/add_user', methods=['GET', 'POST'])
def add_user():
    form = UserForm()
    if form.validate_on_submit():
        new_user = User(
            username=form.username.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data,
            role=form.role.data
        )
        db.session.add(new_user)
        db.session.commit()
        flash('User added successfully!', 'success')
        return redirect(url_for('add_user'))
    return render_template('add_user.html', form=form)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignUpForm()
    if form.validate_on_submit():
        # TODO: Add logic to create a new user
        flash("Account created successfully!", "success")
        return redirect(url_for('login'))
    return render_template('signup.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        # TODO: Add login validation logic
        flash("Login successful!", "success")
        return redirect(url_for('index'))
    return render_template('login.html', form=form)

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    form = FeedbackForm()
    if form.validate_on_submit():
        # TODO: use the campaign_title and details to generate project logic
        flash('Thank you for your feedback! A campaign project will be generated shortly.', 'success')
        return redirect(url_for('feedback'))
    return render_template('feedback.html', form=form)

@app.route('/create_project', methods=['GET', 'POST'])
def create_project():
    form = ProjectForm()

    # Fetch users by role for dropdowns
    designers = User.query.filter_by(role='design').all()
    marketeers = User.query.filter_by(role='marketeer').all()
    clients = User.query.filter_by(role='client').all()

    # Set choices as (id, "Firstname Lastname")
    form.designer.choices = [(u.id, f"{u.first_name} {u.last_name}") for u in designers]
    form.marketeer.choices = [(u.id, f"{u.first_name} {u.last_name}") for u in marketeers]
    form.client.choices = [(u.id, f"{u.first_name} {u.last_name}") for u in clients]

    if form.validate_on_submit():
        project = Project(
            campaign_name=form.campaign_name.data,
            details=form.details.data,
            generated_slogan=form.generated_slogan.data,
            image_url=form.image_url.data,
            designer_id=form.designer.data,
            marketeer_id=form.marketeer.data,
            client_id=form.client.data,
        )
        db.session.add(project)
        db.session.commit()
        flash('Project created successfully!', 'success')
        return redirect(url_for('index'))  # or dashboard route

    return render_template('create_project.html', form=form)

@app.route('/project_sheet')
def project_sheet():
    projects = Project.query.all()
    return render_template('project_sheet.html', projects=projects)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)



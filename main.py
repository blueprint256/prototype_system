import cloudinary
import cloudinary.uploader
from flask import Flask, render_template, flash, redirect, url_for, request
from models import db
from dotenv import load_dotenv
import os
import psycopg2
from models import User, Project
from forms import UserForm, LoginForm, SignUpForm, FeedbackForm, ProjectForm, ChangePasswordForm, ProjectUpdateForm
from flask_login import current_user, LoginManager, login_user, logout_user, login_required
from utils import send_email, body, generate_temp_password

load_dotenv()
app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("APP_SECRET")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URI")

db.init_app(app)

cloudinary.config(
    cloud_name = os.getenv('CLOUD_NAME'),
    api_key = os.getenv('CLOUD_API_KEY'),
    api_secret = os.getenv('CLOUD_API_SECRET'),
    secure = True
)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
@login_required
def index():

    if current_user.role=="system":
        projects= Project.query.all()
    elif current_user.role=="marketeer":
        projects= current_user.marketed_projects.all()
    elif current_user.role=="designer":
        projects=current_user.designed_projects.all()
    else:
        projects = Project.query.all()
    return render_template('index.html', projects=projects)


@app.route('/add_user', methods=['GET', 'POST'])
@login_required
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
        temp_password = generate_temp_password(10)
        new_user.set_password(temp_password)
        new_user.create_password = True
        db.session.add(new_user)
        try:
            db.session.commit()
            email_body = body(f"{form.first_name.data}", temp_password)
            send_email("Welcome to blueprint marketing.", form.email.data, email_body)
            flash('User added successfully!', 'success')
            return redirect(url_for("add_user"))
        except Exception as e:
            flash(f'User could not be added! {e}', 'danger')
            return redirect(url_for('add_user'))
    return render_template('add_user.html', form=form)


@app.route('/feedback', methods=['GET', 'POST'])
@login_required
def feedback():
    form = FeedbackForm()
    if form.validate_on_submit():
        # TODO: use the campaign_title and details to generate project logic
        if form.validate_on_submit():
            project = Project(campaign_name=form.campaign_title.data, details=form.details.data,
                              client_id=current_user.id)
            db.session.add(project)
            try:
                db.session.commit()
                flash("Project successfully created", "success")
                return redirect(url_for("feedback"))
            except Exception as e:
                db.session.rollback()
                flash(f"Project could not be created. Failed with error: {e}")
                return redirect(url_for("feedback"))
        flash('Thank you for your feedback! A campaign project will be generated shortly.', 'success')
        return redirect(url_for('feedback'))
    return render_template('feedback.html', form=form)


@app.route('/create_project', methods=['GET', 'POST'])
@login_required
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
@login_required
def project_sheet():
    projects = Project.query.all()
    return render_template('project_sheet.html', projects=projects)


# project details route
@app.route("/project_detail/<int:project_id>", methods=["GET", "POST"])
def project_detail(project_id):
    current_role = current_user.role
    project = Project.query.get(project_id)
    form = ProjectUpdateForm()

    #marketeers list
    marketeers = User.query.filter_by(role="marketeer").all()
    # print('marketeers', marketeers)
    marketeer_list = [(item.id, item.last_name) for item in marketeers]
    form.marketeer.choices = [("select","Select"),*marketeer_list]
    #designers list
    designers = User.query.filter_by(role="designer").all()
    # print('designers', designers)
    designer_list = [(item.id, item.last_name) for item in designers]
    form.designer.choices=[("select","Select"),*designer_list]
    if form.validate_on_submit():

        if form.img_design.data:
            print("accessed")
            file = form.img_design.data
            print(file.filename)
            try:
                result = cloudinary.uploader.upload(file)
                uploaded_url = result.get('secure_url')
                print(uploaded_url)
                flash(f'File uploaded: {uploaded_url}')
            except Exception as e:
                flash(f"There was an error:{e}", "danger")
                return redirect(url_for('project_detail', project_id=project_id))

            project.img_design=uploaded_url



        if form.designer.data :
            if form.designer.data != "select":
                project.designer_id=form.designer.data

        if form.marketeer.data:
            if form.marketeer.data != "select":
                project.marketeer_id=form.marketeer.data

        if form.status.data:
            if form.status.data != "select":
                project.status = form.status.data

        if form.suggested_slogan.data:
            project.suggested_slogan=form.suggested_slogan.data

        db.session.add(project)

        try:
            db.session.commit()
            flash("Project sucessfully updated")
        except Exception as e:
            db.session.rollback()
            flash(f"There was an error:{e}")

        return redirect(url_for('project_detail', project_id=project_id))
    return render_template("project_details.html", form=form, project=project, user_role=current_role)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignUpForm()
    if form.validate_on_submit():
        # TODO: Add logic to create a new user
        flash("Account created successfully!", "success")
        user = User(username=form.username.data, first_name=form.first_name.data, last_name=form.last_name.data,
                    email=form.email.data)
        # setting the password hash
        user.set_password(form.password.data)
        db.session.add(user)

        try:
            db.session.commit()
            flash(f"User successfully created")
            return redirect(url_for("login"))
        except Exception as e:
            flash(f"There was an error: {e} when registering the user.")
            return redirect(url_for('register'))

    return render_template('signup.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.create_password == True:
            return redirect(url_for("new_user_login"))
        else:
            if user and user.check_password(form.password.data):
                login_user(user, remember=True)
                flash("Login successful!", "success")
                return redirect(url_for('index'))
            else:
                flash("Invalid email or password", "danger")
                return redirect(url_for('login'))

    return render_template('login.html', form=form)


@app.route("/new_user_login", methods=["GET", "POST"])
def new_user_login():
    form = ChangePasswordForm()
    user = User.query.filter_by(email=form.email.data).first()
    if user and user.check_password(form.current_password.data):
        user.create_password = False
        user.set_password(form.new_password.data)
        db.session.add(user)
        try:
            db.session.commit()
            login_user(user, remember=True)
            flash("User successfully added!", "success")
            return redirect(url_for("index"))
        except Exception as e:
            db.session.rollback()
            flash(f"There was an error: {e}", "danger")
            return redirect(url_for("new_user_login"))

    return render_template("new_user_login.html", form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('login'))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import StringField, SubmitField, SelectField, PasswordField, TextAreaField, FileField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, URL


class UserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    role = SelectField('Role', choices=[
        ('system', 'System'),
        ('designer', 'Design'),
        ('marketeer', 'Marketeer'),
        ('client', 'Client')
    ], validators=[DataRequired()])
    submit = SubmitField('Add User')


# Sign up form
class SignUpForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3)])
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class FeedbackForm(FlaskForm):
    campaign_title = StringField('Campaign Title', validators=[DataRequired(), Length(min=3, max=100)])
    details = TextAreaField('Product & Campaign Details', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('Submit Feedback')


class ProjectForm(FlaskForm):
    campaign_name = StringField('Campaign Name', validators=[DataRequired()])
    details = TextAreaField('Details', validators=[Optional()])
    generated_slogan = TextAreaField('Generated Slogan', validators=[Optional()])
    image_url = StringField('Image URL', validators=[Optional(), URL(require_tld=True, message='Invalid URL')])

    # These choices will be set dynamically in the view before rendering
    designer = SelectField('Designer', coerce=int, validators=[Optional()])
    marketeer = SelectField('Marketeer', coerce=int, validators=[Optional()])
    client = SelectField('Client', coerce=int, validators=[Optional()])

    submit = SubmitField('Create Project')


class ChangePasswordForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired()])
    confirm_new_password = PasswordField('Confirm New Password', validators=[
        DataRequired(),
        EqualTo('new_password', message='Passwords must match.')
    ])
    submit = SubmitField('Update Password')


class ProjectUpdateForm(FlaskForm):
    suggested_slogan = TextAreaField('Suggested Slogan',validators=[Optional()])
    img_design = FileField('Upload Design Image', validators=[FileAllowed(['jpg', 'jpeg', 'png'])])
    status = SelectField('Project Status', choices=[
        ('select', 'Select'),
        ('pending', 'Pending'),
        ('in progress', 'In Progress'),
        ('finished', 'Finished')
    ],validators=[Optional()])
    designer = SelectField("Project Designer", choices=[],validators=[Optional()])
    marketeer = SelectField("Project Marketeer", choices=[],validators=[Optional()])
    submit = SubmitField('Update')

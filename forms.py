# from flask_wtf import FlaskForm
# from wtforms import StringField, PasswordField, SelectField
# from wtforms.validators import InputRequired, Email, Length
# from wtforms import RadioField, SubmitField,StringField, PasswordField, SelectField, RadioField, SubmitField, DateField, IntegerField
# from wtforms.validators import DataRequired
# from wtforms import FileField



# # Registration form for user registration
# class RegistrationForm(FlaskForm):
#     name = StringField('Name', validators=[InputRequired(), Length(min=3, max=150)])
#     email = StringField('Email', validators=[InputRequired(), Email(), Length(min=6, max=150)])
#     password = PasswordField('Password', validators=[InputRequired(), Length(min=6, max=150)])
#     role = SelectField('Role', choices=[('Annotator', 'Annotator'), ('Developer', 'Developer')], default='Annotator')

# # Login form for user login
# class LoginForm(FlaskForm):
#     email = StringField('Email', validators=[InputRequired(), Email()])
#     password = PasswordField('Password', validators=[InputRequired()])
    
# class AnnotationForm(FlaskForm):
#     annotation = RadioField('Annotation', choices=[
#         ('Privacy-Related Feature Request', 'Privacy-Related Feature Request'),
#         ('Privacy-Related Bug', 'Privacy-Related Bug'),
#         ('Privacy-Related Feature Request+Bug', 'Privacy-Related Feature Request+Bug'),
#         ('Not Privacy-Related', 'Not Privacy-Related')
#     ])
#     submit = SubmitField('Submit')

# class ScrapeReviewsForm(FlaskForm):
#     app_id = StringField('App ID', validators=[DataRequired()])
#     start_date = DateField('Start Date', validators=[DataRequired()], format='%Y-%m-%d')
#     end_date = DateField('End Date', validators=[DataRequired()], format='%Y-%m-%d')
#     count = IntegerField('Review Count')
#     submit = SubmitField('Scrape')
# # OTP form for OTP verification during registration
# class OTPForm(FlaskForm):
#     otp = StringField('OTP', validators=[InputRequired()])
# class UploadCSVForm(FlaskForm):
#     file = FileField('CSV File', validators=[DataRequired()])
#     submit = SubmitField('Upload')
# class InviteAnnotatorsForm(FlaskForm):
#     invited_annotators_emails = StringField('Emails', validators=[DataRequired()])
#     submit = SubmitField('Invite')
# class ReviewFeedbackForm(FlaskForm):
#     # no fields needed—just CSRF
#     pass

from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, SelectField, RadioField, SubmitField,
    DateField, IntegerField, FileField, HiddenField
)
from wtforms.validators import InputRequired, Email, Length, DataRequired, NumberRange, Optional


# Registration form for user registration
class RegistrationForm(FlaskForm):
    name = StringField('Name', validators=[InputRequired(), Length(min=3, max=150)])
    email = StringField('Email', validators=[InputRequired(), Email(), Length(min=6, max=150)])
    password = PasswordField('Password', validators=[InputRequired(), Length(min=6, max=150)])
    role = SelectField('Role', choices=[('Annotator', 'Annotator'), ('Developer', 'Developer')], default='Annotator')


# Login form for user login
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Email()])
    password = PasswordField('Password', validators=[InputRequired()])


class AnnotationForm(FlaskForm):
    annotation = RadioField(
        'Annotation',
        choices=[
            ('Privacy-Related Feature Request', 'Privacy-Related Feature Request'),
            ('Privacy-Related Bug', 'Privacy-Related Bug'),
            ('Privacy-Related Feature Request+Bug', 'Privacy-Related Feature Request+Bug'),
            ('Not Privacy-Related', 'Not Privacy-Related')
        ],
        validators=[DataRequired()]
    )

    # 🔴 NEW: rationale / span info (filled by JS before submit)
    rationale_text = HiddenField('Rationale Text')      # exact highlighted substring
    rationale_start = HiddenField('Rationale Start')    # start index in review text
    rationale_end = HiddenField('Rationale End')        # end index (exclusive)

    submit = SubmitField('Submit')


SCRAPE_DEFAULT = 1000
SCRAPE_MAX = 5000


class ScrapeReviewsForm(FlaskForm):
    app_id = StringField('App ID', validators=[DataRequired(), Length(max=200)])
    start_date = DateField('Start Date', validators=[DataRequired()], format='%Y-%m-%d')
    end_date = DateField('End Date', validators=[DataRequired()], format='%Y-%m-%d')
    count = IntegerField('Max reviews', default=SCRAPE_DEFAULT,
                         validators=[Optional(), NumberRange(min=1, max=SCRAPE_MAX)])
    submit = SubmitField('Scrape')


# OTP form for OTP verification during registration
class OTPForm(FlaskForm):
    otp = StringField('OTP', validators=[InputRequired()])


class UploadCSVForm(FlaskForm):
    file = FileField('CSV File', validators=[DataRequired()])
    submit = SubmitField('Upload')


class InviteAnnotatorsForm(FlaskForm):
    invited_annotators_emails = StringField('Emails', validators=[DataRequired()])
    submit = SubmitField('Invite')


class ReviewFeedbackForm(FlaskForm):
    # no fields needed—just CSRF
    pass

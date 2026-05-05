from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, ValidationError
from models import User

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Create Account')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered.')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')


class BucketListForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional(), Length(max=500)])
    category = SelectField('Category', choices=[
        ('General', '🌟 General'),
        ('Travel', '✈️ Travel'),
        ('Adventure', '🧗 Adventure'),
        ('Health', '💪 Health & Fitness'),
        ('Learning', '📚 Learning'),
        ('Career', '💼 Career'),
        ('Family', '👨‍👩‍👧 Family'),
        ('Creative', '🎨 Creative'),
        ('Financial', '💰 Financial'),
        ('Social', '🤝 Social'),
    ])
    color = SelectField('Color', choices=[
        ('#6366f1', 'Indigo'),
        ('#ec4899', 'Pink'),
        ('#f59e0b', 'Amber'),
        ('#10b981', 'Emerald'),
        ('#3b82f6', 'Blue'),
        ('#ef4444', 'Red'),
        ('#8b5cf6', 'Violet'),
        ('#14b8a6', 'Teal'),
    ])
    submit = SubmitField('Save')


class BucketItemForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional(), Length(max=1000)])
    deadline = DateField('Deadline', validators=[Optional()], format='%Y-%m-%d')
    status = SelectField('Status', choices=[('pending', 'Pending'), ('completed', 'Completed')])
    priority = SelectField('Priority', choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')])
    submit = SubmitField('Save')
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, IntegerField, TextAreaField, FloatField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember Me")
    submit = SubmitField("Login")

class RegisterForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Register")

class ProfileForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    submit = SubmitField("Update Profile")

class StockForm(FlaskForm):
    ticker = StringField("Ticker", validators=[DataRequired(), Length(min=1, max=10)])
    name = StringField("Name", validators=[DataRequired()])
    sector = StringField("Sector", validators=[DataRequired()])
    price = FloatField("Price", validators=[DataRequired(), NumberRange(min=0.01)])
    description = TextAreaField("Description")
    submit = SubmitField("Save")

class UserForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    role = SelectField("Role", choices=[("user","User"),("admin","Admin")])
    approved = BooleanField("Approved")
    submit = SubmitField("Save")

class TradeForm(FlaskForm):
    quantity = IntegerField("Quantity", validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField("Submit Order")

class CommentForm(FlaskForm):
    body = TextAreaField("Comment", validators=[DataRequired(), Length(min=1, max=500)])
    submit = SubmitField("Post")

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

print("Found this!!")

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

print(db)
print(migrate)
print(login_manager)

from google.cloud.sql.connector import Connector
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from schema import Base, EmailTemplate, PhishingType
import os
from argparse import ArgumentParser

parser = ArgumentParser()
parser.add_argument("remote", action="store_true")
args = parser.parse_args()
remote = args.remote

if remote:
    # initialize Connector object
    connector = Connector()

    # initialize SQLAlchemy connection pool with Connector
    engine = create_engine(
        "mysql+pymysql://",
        creator=lambda: connector.connect(
            "corded-protocol-477414-k9:europe-west2:ripple-safe-db",
            "pymysql",
            user="backend-user",
            password=os.environ.get("DB_PASSWORD"),
            db="ripple-safe"
        ),
    )
else:
    engine = create_engine(f"sqlite:///test.db", echo=True)

# # Delete DB if existing (for testing purposes)
# db_path = "test.db"
# if os.path.isfile(db_path): os.remove(db_path)
#
# # Creating ORM objects and writing them to the DB
# engine = create_engine(f"sqlite:///{db_path}", echo=True)

Base.metadata.create_all(engine)

with Session(engine) as session:
        phishing_types = [PhishingType(name=n) for n in ["Banking", "Romance", "Package"]]

        test_email_template = EmailTemplate(
            phishing_type=phishing_types[0],
            subject_template="Nationwide: {fname}, your password needs updated",
            body_template="<p>Good afternoon Mr. {lname},</p><p>Your password has expired and needs to be renewed. It is very important that you do this in order to prevent scams and unauthorized use of your account. Please use the link below to change your password for your Nationwide account:</p><p><a href={traplink}>http://nationwide.com/changePassword</a></p>"
        )
        
        session.add_all(phishing_types)
        session.add_all([test_email_template])
        session.commit()
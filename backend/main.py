from flask import Flask, request, jsonify
from dotenv import load_dotenv
from google.cloud.sql.connector import Connector
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from schema import PhishingType, EmailTemplate, UserTarget, Attack
from argparse import ArgumentParser
import os
import re
import yagmail as yag

parser = ArgumentParser()
parser.add_argument("--remote", action="store_true")
args = parser.parse_args()
remote = args.remote
print(remote)

app = Flask(__name__)

load_dotenv()

email_source = "rippleflowtesting@gmail.com"

# local DB access

# # Creating ORM objects and writing them to the DB
# engine = create_engine(f"sqlite:///test.db", echo=True)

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

def nullable_format(s: str, **kwargs):
    """Searches for formatting fields (e.g. "{fname}") in the given string,
    then replaces each occurence with a with the corresponding kwarg of the
    same name, if there is one. Default behaviour is no substitution."""
    field_names = re.findall(r"{(\w+)}", s)
    for keyw in kwargs.keys():
        if keyw in field_names:
            s = re.sub(r"{"+keyw+r"}", kwargs[keyw], s)
    return s

def send_attack(attack: Attack, session: Session) -> bool:
    template = attack.email_template
    user = attack.user_target

    subject = nullable_format(
        template.subject_template,
        fname=user.first_name,
        lname=user.last_name,
    )
    body = nullable_format(
        template.body_template,
        fname=user.first_name,
        lname=user.last_name,
        traplink=attack.link_redirect_url
    )

    print(f"Sending email attack to {user.email_address}")
    print(f"Subject: {subject}")
    print(f"Body: {body}")

    print(yag.SMTP(email_source).send(user.email_address, subject, body))

    # Update attack info
    attack.sent = True
    session.commit() # SQLAlchemy automatically detects ORM object changes

@app.post("/add_user_and_send_attack")
def add_user_and_send_attack():
    try:
        # TODO: Argument sanitisation
        user_fname = request.args.get("user_fname")
        user_lname = request.args.get("user_lname")
        user_email = request.args.get("user_email")
        link_redirect = request.args.get("link_redirect")
        with Session(engine) as session:
            # TODO: Check for existing users
            user = UserTarget(
                first_name = user_fname,
                last_name = user_lname,
                email_address = user_email
            )

            # Reading random 'banking' scam email template
            template = session.scalar(select(EmailTemplate).join(
                EmailTemplate.phishing_type
            ).where(
                PhishingType.name == "Banking"
            ).order_by(
                func.random()
            ))

            # Creating attack record
            attack = Attack(
                email_template = template,
                user_target = user,
                link_redirect_url = link_redirect
            )

            session.add_all([user, attack])
            session.commit()

            # TODO: Add handling for yagmail errors
            send_attack(attack, session)
            attack.sent = True
            session.commit()

            return jsonify("Success!")
    except Exception as e:
        return jsonify(str(e))

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = '*'
    response.headers['Access-Control-Allow-Methods'] = '*'
    return response 

if __name__ == '__main__':
    
    app.run(port=8080, debug=True)
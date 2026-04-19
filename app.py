from app import create_app
from app.extensions import db, init_redis

flask_app = create_app()
init_redis(flask_app)

with flask_app.app_context():
    db.create_all()

if __name__ == "__main__":
    flask_app.run(debug=False)

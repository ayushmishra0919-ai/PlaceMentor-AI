import os
from app import create_app
from app.models import User
from app.services.seed_service import seed_demo_data

app = create_app()

# Auto-seed once on fresh empty local SQLite databases so first run works out of the box.
if os.getenv("AUTO_SEED_DEMO", "true").lower() == "true":
    with app.app_context():
        if User.query.count() == 0:
            seed_demo_data(reset=False)

if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=debug)

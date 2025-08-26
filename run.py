import os
from app import create_app, db
from app.models import User, Stock, Transaction, Comment
from flask_migrate import upgrade

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {"db": db, "User": User, "Stock": Stock, "Transaction": Transaction, "Comment": Comment}

# If run directly, ensure DB is migrated and seeded once
if __name__ == "__main__":
    with app.app_context():
        try:
            upgrade()
        except Exception as e:
            print("Migration upgrade skipped or failed:", e)
    app.run(debug=True)

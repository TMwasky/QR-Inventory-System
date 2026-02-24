# 1. Tells Flask where the app is
export FLASK_APP=run.py 

# 2. Initialize the migrations folder
flask db init

# 3. Create the migration script based on your models
flask db migrate -m "create user and device tables"

# 4. Apply the changes to create 'app.db'
flask db upgrade

# 5. Run the app
python run.py
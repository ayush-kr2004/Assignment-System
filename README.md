# Flask Student Assignment Management App

This is a simple Flask web application for managing students, teachers, and assignments. It supports user registration, login, teacher assignment management, and student dashboards.

## Features

- Student and teacher login/registration
- Teachers can assign assignments to students
- Students can view and update assignment status
- Profile management and password change
- Session-based authentication

## Setup

1. **Clone the repository** and navigate to the project directory.

2. **Create a virtual environment** (optional but recommended):

   ```sh
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install dependencies**:

   ```sh
   pip install -r requirement.txt
   ```

4. **Set environment variables** (optional):

   - `SQLALCHEMY_DATABASE_URI` (default: `sqlite:///data.db`)
   - `SECRET_KEY` (default: `laarchatbe`)

5. **Run the application**:

   ```sh
   python app.py
   ```

6. **Access the app** at [http://localhost:5001](http://localhost:5001)

## Project Structure

- `app.py` - Main Flask application
- `templates/` - HTML templates
- `instance/data.db` - SQLite database (auto-created)
- `requirement.txt` - Python dependencies

## License

MIT
from apiflask import APIFlask
from src.adapter.web.routes import register_routes
from src.adapter.composition.factory import create_app_use_cases
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = APIFlask(__name__, title="Clean Architecture Todo API")
    use_cases = create_app_use_cases()
    register_routes(app, use_cases)
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5500)
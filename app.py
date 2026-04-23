import os

from flask import Flask, render_template, request, redirect, url_for
from data_manager import DataManager
from models import db, User, Movie

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{os.path.join(basedir, 'data/movies.db')}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

data_manager = DataManager()


@app.route("/")
def index():
    users = data_manager.get_users()
    return render_template("index.html", users=users)


@app.route("/users", methods=["POST"])
def create_user():
    name = request.form.get("name")

    if not name:
        return "User name is required.", 400

    try:
        data_manager.create_user(name)
    except Exception as error:
        print("Error creating user:", error)
        return render_template("500.html"), 500

    return redirect(url_for("index"))


@app.route("/users/<int:user_id>/movies", methods=["GET", "POST"])
def get_movies(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        title = request.form.get("title")
        director = request.form.get("director")
        year_raw = request.form.get("year")
        poster_url = request.form.get("poster_url")

        if not title:
            return "Movie title is required.", 400

        try:
            year = int(year_raw) if year_raw else None

            movie = Movie(
                name=title,
                director=director,
                year=year,
                poster_url=poster_url,
                user_id=user_id
            )

            data_manager.add_movie(movie)
        except Exception as error:
            print("Error adding movie:", error)
            return render_template("500.html"), 500

        return redirect(url_for("get_movies", user_id=user_id))

    movies = data_manager.get_movies(user_id)
    return render_template("movies.html", user=user, movies=movies)


@app.route("/users/<int:user_id>/movies/<int:movie_id>/update", methods=["POST"])
def update_movie(user_id, movie_id):
    user = User.query.get_or_404(user_id)
    new_title = request.form.get("new_title")

    if not new_title:
        return redirect(url_for("get_movies", user_id=user.id))

    try:
        data_manager.update_movie(movie_id, new_title)
    except Exception as error:
        print("Error updating movie:", error)
        return render_template("500.html"), 500

    return redirect(url_for("get_movies", user_id=user.id))


@app.route("/users/<int:user_id>/movies/<int:movie_id>/delete", methods=["POST"])
def delete_movie(user_id, movie_id):
    user = User.query.get_or_404(user_id)

    try:
        data_manager.delete_movie(movie_id)
    except Exception as error:
        print("Error deleting movie:", error)
        return render_template("500.html"), 500

    return redirect(url_for("get_movies", user_id=user.id))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template("500.html"), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(host="0.0.0.0", port=5002, debug=True)
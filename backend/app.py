from flask import Flask, render_template, request, redirect, url_for
from database import create_tables, get_db_connection

app = Flask(__name__)

create_tables()


@app.route("/")
def home():
    return """
    <h1>Smart Bus Scheduler</h1>
    <h2>Welcome to our Bus Management System!</h2>

    <a href="/buses">Manage Buses</a><br><br>
    <a href="/drivers">Manage Drivers</a><br><br>
    <a href="/routes">Manage Routes</a><br><br>
    <a href="/trips">Manage Trips</a>
    """


# ---------------- BUS MANAGEMENT ----------------

@app.route("/buses")
def buses():
    connection = get_db_connection()
    bus_list = connection.execute("SELECT * FROM buses").fetchall()
    connection.close()
    return render_template("buses.html", buses=bus_list)


@app.route("/add-bus", methods=["POST"])
def add_bus():
    bus_number = request.form["bus_number"]
    bus_type = request.form["bus_type"]
    capacity = request.form["capacity"]

    connection = get_db_connection()
    connection.execute(
        """INSERT INTO buses (bus_number, bus_type, capacity)
           VALUES (?, ?, ?)""",
        (bus_number, bus_type, capacity)
    )
    connection.commit()
    connection.close()
    return redirect(url_for("buses"))


@app.route("/delete-bus/<int:bus_id>", methods=["POST"])
def delete_bus(bus_id):
    connection = get_db_connection()
    connection.execute("DELETE FROM buses WHERE id = ?", (bus_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("buses"))


@app.route("/edit-bus/<int:bus_id>", methods=["GET", "POST"])
def edit_bus(bus_id):
    connection = get_db_connection()

    if request.method == "POST":
        connection.execute(
            """UPDATE buses
               SET bus_number = ?, bus_type = ?, capacity = ?
               WHERE id = ?""",
            (
                request.form["bus_number"],
                request.form["bus_type"],
                request.form["capacity"],
                bus_id
            )
        )
        connection.commit()
        connection.close()
        return redirect(url_for("buses"))

    bus = connection.execute(
        "SELECT * FROM buses WHERE id = ?", (bus_id,)
    ).fetchone()

    connection.close()

    if bus is None:
        return "Bus not found", 404

    return render_template("edit_bus.html", bus=bus)


# ---------------- DRIVER MANAGEMENT ----------------

@app.route("/drivers")
def drivers():
    connection = get_db_connection()
    driver_list = connection.execute("SELECT * FROM drivers").fetchall()
    connection.close()
    return render_template("drivers.html", drivers=driver_list)


@app.route("/add-driver", methods=["POST"])
def add_driver():
    connection = get_db_connection()
    connection.execute(
        """INSERT INTO drivers (name, phone, license_number)
           VALUES (?, ?, ?)""",
        (
            request.form["name"],
            request.form["phone"],
            request.form["license_number"]
        )
    )
    connection.commit()
    connection.close()
    return redirect(url_for("drivers"))


@app.route("/delete-driver/<int:driver_id>", methods=["POST"])
def delete_driver(driver_id):
    connection = get_db_connection()
    connection.execute(
        "DELETE FROM drivers WHERE id = ?", (driver_id,)
    )
    connection.commit()
    connection.close()
    return redirect(url_for("drivers"))


@app.route("/edit-driver/<int:driver_id>", methods=["GET", "POST"])
def edit_driver(driver_id):
    connection = get_db_connection()

    if request.method == "POST":
        connection.execute(
            """UPDATE drivers
               SET name = ?, phone = ?, license_number = ?
               WHERE id = ?""",
            (
                request.form["name"],
                request.form["phone"],
                request.form["license_number"],
                driver_id
            )
        )
        connection.commit()
        connection.close()
        return redirect(url_for("drivers"))

    driver = connection.execute(
        "SELECT * FROM drivers WHERE id = ?", (driver_id,)
    ).fetchone()

    connection.close()

    if driver is None:
        return "Driver not found", 404

    return render_template("edit_driver.html", driver=driver)


# ---------------- ROUTE MANAGEMENT ----------------

@app.route("/routes")
def routes():
    connection = get_db_connection()
    route_list = connection.execute("SELECT * FROM routes").fetchall()
    connection.close()
    return render_template("routes.html", routes=route_list)


@app.route("/add-route", methods=["POST"])
def add_route():
    connection = get_db_connection()
    connection.execute(
        """INSERT INTO routes
           (route_name, start_location, end_location, distance_km)
           VALUES (?, ?, ?, ?)""",
        (
            request.form["route_name"],
            request.form["start_location"],
            request.form["end_location"],
            request.form["distance_km"]
        )
    )
    connection.commit()
    connection.close()
    return redirect(url_for("routes"))


@app.route("/delete-route/<int:route_id>", methods=["POST"])
def delete_route(route_id):
    connection = get_db_connection()
    connection.execute("DELETE FROM routes WHERE id = ?", (route_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("routes"))


@app.route("/edit-route/<int:route_id>", methods=["GET", "POST"])
def edit_route(route_id):
    connection = get_db_connection()

    if request.method == "POST":
        connection.execute(
            """UPDATE routes
               SET route_name = ?, start_location = ?,
                   end_location = ?, distance_km = ?
               WHERE id = ?""",
            (
                request.form["route_name"],
                request.form["start_location"],
                request.form["end_location"],
                request.form["distance_km"],
                route_id
            )
        )
        connection.commit()
        connection.close()
        return redirect(url_for("routes"))

    route = connection.execute(
        "SELECT * FROM routes WHERE id = ?", (route_id,)
    ).fetchone()

    connection.close()

    if route is None:
        return "Route not found", 404

    return render_template("edit_route.html", route=route)


# ---------------- TRIP MANAGEMENT ----------------

@app.route("/trips")
def trips():
    connection = get_db_connection()

    trip_list = connection.execute("""
        SELECT trips.*,
               buses.bus_number,
               drivers.name AS driver_name,
               routes.route_name
        FROM trips
        JOIN buses ON trips.bus_id = buses.id
        JOIN drivers ON trips.driver_id = drivers.id
        JOIN routes ON trips.route_id = routes.id
        ORDER BY trips.id DESC
    """).fetchall()

    # Get buses for the dropdown
    buses_list = connection.execute(
        "SELECT * FROM buses"
    ).fetchall()

    # Get drivers for the dropdown
    drivers_list = connection.execute(
        "SELECT * FROM drivers"
    ).fetchall()

    # Get routes for the dropdown
    routes_list = connection.execute(
        "SELECT * FROM routes"
    ).fetchall()

    connection.close()

    return render_template(
        "trips.html",
        trips=trip_list,
        buses=buses_list,
        drivers=drivers_list,
        routes=routes_list
    )


@app.route("/add-trip", methods=["POST"])
def add_trip():
    connection = get_db_connection()

    connection.execute(
        """INSERT INTO trips
           (bus_id, driver_id, route_id, travel_date,
            departure_time, arrival_time)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            request.form["bus_id"],
            request.form["driver_id"],
            request.form["route_id"],
            request.form["travel_date"],
            request.form["departure_time"],
            request.form["arrival_time"]
        )
    )

    connection.commit()
    connection.close()

    return redirect(url_for("trips"))


@app.route("/delete-trip/<int:trip_id>", methods=["POST"])
def delete_trip(trip_id):
    connection = get_db_connection()

    connection.execute(
        "DELETE FROM trips WHERE id = ?", (trip_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("trips"))


@app.route("/edit-trip/<int:trip_id>", methods=["GET", "POST"])
def edit_trip(trip_id):
    connection = get_db_connection()

    if request.method == "POST":
        connection.execute(
            """UPDATE trips
               SET bus_id = ?, driver_id = ?, route_id = ?,
                   travel_date = ?, departure_time = ?,
                   arrival_time = ?
               WHERE id = ?""",
            (
                request.form["bus_id"],
                request.form["driver_id"],
                request.form["route_id"],
                request.form["travel_date"],
                request.form["departure_time"],
                request.form["arrival_time"],
                trip_id
            )
        )

        connection.commit()
        connection.close()

        return redirect(url_for("trips"))

    trip = connection.execute(
        "SELECT * FROM trips WHERE id = ?", (trip_id,)
    ).fetchone()

    buses_list = connection.execute(
        "SELECT * FROM buses"
    ).fetchall()

    drivers_list = connection.execute(
        "SELECT * FROM drivers"
    ).fetchall()

    routes_list = connection.execute(
        "SELECT * FROM routes"
    ).fetchall()

    connection.close()

    if trip is None:
        return "Trip not found", 404

    return render_template(
        "edit_trip.html",
        trip=trip,
        buses=buses_list,
        drivers=drivers_list,
        routes=routes_list
    )


if __name__ == "__main__":
    app.run(debug=True)
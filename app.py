
from flask import Flask, render_template, jsonify
import datetime

from underground import metadata, SubwayFeed

app = Flask(__name__)

ROUTE = "Q"

# Replace the second stop ID with your actual southbound stop ID.
STOPS = {
    "D38N": "96TH ST",
    "D38S": "STILLWELL AVE"
}


def get_next_trains(arrivals):
    if not arrivals:
        return []

    tz_info = arrivals[0].tzinfo
    now = datetime.datetime.now(tz_info)

    upcoming = []

    for arrival in arrivals:
        diff = (arrival - now).total_seconds()

        if diff >= 0:
            upcoming.append(int(diff / 60))

    return sorted(upcoming)[:3]


def get_train_data():
    url = metadata.resolve_url(ROUTE)
    feed = SubwayFeed.get(url)

    stop_data = feed.extract_stop_dict()[ROUTE]

    results = []

    for stop_id, direction in STOPS.items():
        arrivals = stop_data.get(stop_id, [])

        results.append({
            "line": ROUTE,
            "direction": direction,
            "times": get_next_trains(arrivals)
        })

    return results


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/trains")
def trains():
    try:
        return jsonify({
            "stops": get_train_data(),
            "updated": datetime.datetime.now().strftime("%I:%M:%S %p")
        })

    except Exception:
        app.logger.exception("Error fetching MTA trains")

        return jsonify({
            "error": "Unable to retrieve train arrivals"
        }), 500


if __name__ == "__main__":
    app.run(
        host='192.168.1.168',
        port='5000',
        debug=True
    )

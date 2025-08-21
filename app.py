from flask import Flask, request
from flask_restful import Resource, Api
from datetime import datetime

app = Flask(__name__)
api = Api(app)

# In-memory event storage
events = {}
event_counter = 1


def validate_date(date_str):
    """Validate date format (YYYY-MM-DD)"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


class EventListResource(Resource):
    def get(self):
        """GET /events -> list all events"""
        return {"events": list(events.values())}, 200

    def post(self):
        """POST /events -> create new event"""
        global event_counter
        data = request.get_json()

        name = data.get("name")
        date = data.get("date")
        location = data.get("location")

        errors = {}
        if not name:
            errors["name"] = "Event name is required"
        if not date:
            errors["date"] = "Event date is required"
        elif not validate_date(date):
            errors["date"] = "Date must be in YYYY-MM-DD format"
        if not location:
            errors["location"] = "Event location is required"

        if errors:
            return {"message": "Validation error", "errors": errors}, 400

        events[event_counter] = {
            "id": event_counter,
            "name": name,
            "date": date,
            "location": location
        }
        created = events[event_counter]
        event_counter += 1
        return {"message": "Event created", "event": created}, 201


class EventResource(Resource):
    def get(self, id):
        """GET /events/<id> -> get event"""
        if id not in events:
            return {"message": "Event not found"}, 404
        return events[id], 200

    def put(self, id):
        """PUT /events/<id> -> update event"""
        if id not in events:
            return {"message": "Event not found"}, 404

        data = request.get_json()
        event = events[id]

        if "name" in data and not data["name"]:
            return {"message": "Validation error", "errors": {"name": "Name cannot be empty"}}, 400
        if "date" in data:
            if not data["date"]:
                return {"message": "Validation error", "errors": {"date": "Date cannot be empty"}}, 400
            if not validate_date(data["date"]):
                return {"message": "Validation error", "errors": {"date": "Date must be YYYY-MM-DD"}}, 400

        event["name"] = data.get("name", event["name"])
        event["date"] = data.get("date", event["date"])
        event["location"] = data.get("location", event["location"])
        return {"message": "Event updated", "event": event}, 200

    def delete(self, id):
        """DELETE /events/<id> -> remove event"""
        if id not in events:
            return {"message": "Event not found"}, 404
        deleted = events.pop(id)
        return {"message": "Event deleted", "event": deleted}, 200


# Register resources
api.add_resource(EventListResource, "/events")
api.add_resource(EventResource, "/events/<int:id>")

if __name__ == "__main__":
    app.run(debug=True)

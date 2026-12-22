"""Bus Seat Booking System — Flask Web UI (static / in-memory)."""
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "bus-booking-secret-key"   # needed for flash messages

ROWS = 10
SEATS_PER_ROW = ["A", "B", "C", "D"]
FARE = 500.0

# ------------------ STATIC IN-MEMORY STATE ------------------
seats = {f"{r}{s}": None for r in range(1, ROWS + 1) for s in SEATS_PER_ROW}
bookings = {}


def seat_type(seat_no):
    return "Window" if seat_no[-1] in ("A", "D") else "Aisle"


def next_booking_id():
    return f"BK{1001 + len(bookings)}"


# ------------------ ROUTES ------------------
@app.route("/")
def index():
    available = sum(1 for v in seats.values() if v is None)
    return render_template(
        "index.html",
        rows=ROWS,
        seats_per_row=SEATS_PER_ROW,
        seats=seats,
        bookings=bookings,
        fare=FARE,
        available_count=available,
    )


@app.route("/book", methods=["POST"])
def book():
    seat_no = request.form.get("seat", "").strip().upper()
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()

    if seat_no not in seats:
        flash(f"Invalid seat number: {seat_no}", "error")
        return redirect(url_for("index"))
    if seats[seat_no] is not None:
        flash(f"Seat {seat_no} is already booked.", "error")
        return redirect(url_for("index"))
    if not name:
        flash("Passenger name is required.", "error")
        return redirect(url_for("index"))
    if not (phone.isdigit() and len(phone) == 10):
        flash("Phone must be exactly 10 digits.", "error")
        return redirect(url_for("index"))

    bid = next_booking_id()
    seats[seat_no] = {"passenger": name, "phone": phone, "booking_id": bid}
    bookings[bid] = {
        "seat": seat_no,
        "passenger": name,
        "phone": phone,
        "type": seat_type(seat_no),
        "fare": FARE,
    }
    flash(
        f"Booking confirmed! {bid} — Seat {seat_no} ({seat_type(seat_no)}) "
        f"for {name}. Fare: ₹{FARE:.2f}",
        "success",
    )
    return redirect(url_for("index"))


@app.route("/cancel", methods=["POST"])
def cancel():
    bid = request.form.get("booking_id", "").strip().upper()
    if bid not in bookings:
        flash(f"Booking ID {bid} not found.", "error")
        return redirect(url_for("index"))
    info = bookings.pop(bid)
    seats[info["seat"]] = None
    flash(
        f"Booking {bid} cancelled. Seat {info['seat']} is now free. "
        f"Refund: ₹{info['fare']:.2f}",
        "success",
    )
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Simple health endpoint (nice for Docker healthchecks)."""
    return {"status": "ok"}, 200

if __name__ == "__main__":
    # 0.0.0.0 so the port is reachable from outside the container
    app.run(host="0.0.0.0", port=5000, debug=False)

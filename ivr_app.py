from flask import Flask, request, Response
from plivo import plivoxml, RestClient

app = Flask(__name__)

# -----------------------
# Plivo Credentials
# -----------------------
PLIVO_AUTH_ID = ""
PLIVO_AUTH_TOKEN = ""
PLIVO_NUMBER = ""

# Initialize Plivo client
client = RestClient(auth_id=PLIVO_AUTH_ID, auth_token=PLIVO_AUTH_TOKEN)

# -----------------------
# Route to make outbound call
# -----------------------
@app.route("/make_call", methods=['GET'])
def make_call():
    to_number = request.args.get('to')  # Pass ?to=+91XXXXXXXXXX
    if not to_number:
        return "Please provide a number using ?to=+91XXXXXXXXXX", 400

    answer_url = "https://joanna-unpoisonous-thiago.ngrok-free.dev/ivr"

    try:
        response = client.calls.create(
            from_=PLIVO_NUMBER,
            to_=[to_number],
            answer_url=answer_url,
            answer_method="GET"
        )
        return f"Call initiated: {response}"
    except Exception as e:
        return f"Error initiating call: {str(e)}", 500

# -----------------------
# Simple IVR for language selection
# -----------------------
@app.route("/ivr", methods=['GET', 'POST'])
def ivr():
    d = plivoxml.ResponseElement()
    digit = request.values.get('Digits')

    if not digit:
        # Ask for language
        getdigits = plivoxml.GetDigitsElement(
            action="/ivr",
            method="POST",
            timeout=10,
            num_digits=1
        )
        getdigits.add_speak("Press 1 for English. Press 2 for Spanish.")
        d.add(getdigits)
        d.add_speak("No input received. Goodbye.")
    else:
        # Respond based on language
        if digit == '1':
            d.add_speak("Hello! You selected English.")
        elif digit == '2':
            d.add_speak("¡Hola! Seleccionaste Español.")
        else:
            d.add_speak("Invalid input. Goodbye.")

    return Response(str(d), mimetype='text/xml')


# -----------------------
# Main
# -----------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

from flask import (
    Blueprint,
    render_template,
    request,
    jsonify
)

from flask_login import login_required

from chatbot import get_chatbot_response


chatbot_bp = Blueprint(
    "chatbot",
    __name__
)


@chatbot_bp.route("/chatbot")
@login_required
def chatbot_page():

    return render_template(
        "chatbot.html"
    )


@chatbot_bp.route(
    "/api/chatbot",
    methods=["POST"]
)
@login_required
def chatbot_api():

    data = request.get_json(
        silent=True
    )

    if not isinstance(data, dict):

        return jsonify({
            "reply": "Invalid request."
        }), 400

    message = data.get(
        "message", ""
    )

    if not isinstance(message, str):

        return jsonify({
            "reply": "Please enter a valid message."
        }), 400

    if not message.strip():

        return jsonify({
            "reply": "Please enter a question."
        }), 400

    if len(message) > 500:

        return jsonify({
            "reply": "Message is too long."
        }), 400

    response = get_chatbot_response(
        message
    )

    return jsonify({
        "reply": response
    })

import azure.functions as func
import json

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="chat", methods=["POST"])
def chat(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
        message = data.get("message", "").strip()

        if not message:
            return func.HttpResponse(
                json.dumps({"error": "Message is required"}),
                status_code=400,
                mimetype="application/json"
            )

        # Foundry agent connection will be added next.

        return func.HttpResponse(
            json.dumps({"reply": "Your message was received: " + message}),
            status_code=200,
            mimetype="application/json"
        )

    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON request"}),
            status_code=400,
            mimetype="application/json"
        )

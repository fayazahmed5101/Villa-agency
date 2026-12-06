
import azure.functions as func
import json
import os

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="chat", methods=["POST"])
def chat(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
        message = data.get("message", "").strip()
        conversation_id = data.get("conversation_id")

        if not message:
            return func.HttpResponse(
                json.dumps({"error": "Message is required"}),
                status_code=400,
                mimetype="application/json"
            )

        endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
        agent_name = os.environ["FOUNDRY_AGENT_NAME"]

        with (
            DefaultAzureCredential() as credential,
            AIProjectClient(
                endpoint=endpoint,
                credential=credential,
                allow_preview=True
            ) as project_client
        ):
            openai_client = project_client.get_openai_client(
                agent_name=agent_name
            )

            if not conversation_id:
                conversation = openai_client.conversations.create()
                conversation_id = conversation.id

            response = openai_client.responses.create(
                conversation=conversation_id,
                input=[
                    {"role": "user", "content": message}
                ]
            )

            return func.HttpResponse(
                json.dumps({
                    "reply": response.output_text,
                    "conversation_id": conversation_id
                }),
                status_code=200,
                mimetype="application/json"
            )

    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON request"}),
            status_code=400,
            mimetype="application/json"
        )

    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": "Chat service error", "details": str(e)}),
            status_code=500,
            mimetype="application/json"
        )

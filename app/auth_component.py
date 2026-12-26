
import os

import streamlit as st


API_BASE_URL = os.getenv(
    "BACKEND_API_URL",
    "http://localhost:8000",
)


auth_request = st.components.v2.component(
    name="auth_request",
    html="""
        <div id="auth-status">Waiting for request...</div>
    """,
    js="""
    export default function(component) {
        const { data, setStateValue, parentElement } = component;

        if (!data?.request_id) return;

        const status = parentElement.querySelector("#auth-status");
        const host = parentElement.host || parentElement;

        // Prevent the same request from running again on a rerun.
        if (host.dataset.lastRequest === data.request_id) return;

        host.dataset.lastRequest = data.request_id;
        status.textContent = "Connecting...";

        async function sendRequest() {
            try {
                const options = {
                    method: data.method || "GET",
                    credentials: "include",
                    headers: {
                        "Content-Type": "application/json",
                    },
                };

                // Attach a JSON body only when a payload exists.
                if (data.payload) {
                    options.body = JSON.stringify(data.payload);
                }

                const response = await fetch(
                    `${data.api_base_url}${data.path}`,
                    options
                );

                const result = await response.json();

                setStateValue("response", {
                    success: response.ok,
                    status: response.status,
                    data: result,
                });

                status.textContent = response.ok
                    ? "Request completed."
                    : "Request failed.";

            } catch (error) {
                setStateValue("response", {
                    success: false,
                    error: error.message,
                });

                status.textContent = "Backend connection failed.";
            }
        }

        sendRequest();
    }
    """,
)


def mount_auth_request(
    path,
    method="GET",
    request_id="",
    payload=None,
):
    """Send a browser request to the FastAPI backend."""

    return auth_request(
        data={
            "api_base_url": API_BASE_URL,
            "path": path,
            "method": method,
            "request_id": request_id,
            "payload": payload,
        },
        default={"response": None},
        key="auth_browser_component",
        on_response_change=lambda: None,
    )

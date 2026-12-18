import requests

from config import (
    API_BASE,
    API_KEY,
    MODEL,
    MAX_TOKENS,
    TEMPERATURE,
    REQUEST_TIMEOUT,
    SYSTEM_PROMPT,
)


class AIEngine:
    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "Content-Type": "application/json",
        })

        if API_KEY:
            self.session.headers.update({
                "Authorization": f"Bearer {API_KEY}"
            })

    def chat(self, messages):
        if not API_KEY:
            return "ERROR: Missing AI_API_KEY in .env"

        payload = {
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                *messages
            ],
            "temperature": TEMPERATURE,
            "max_tokens": MAX_TOKENS,
        }

        try:
            response = self.session.post(
                f"{API_BASE}/chat/completions",
                json=payload,
                timeout=REQUEST_TIMEOUT,
            )

            response.raise_for_status()

            data = response.json()

            content = data["choices"][0]["message"]["content"]

            if not isinstance(content, str):
                return "ERROR: Invalid response format."

            return content.strip()

        except requests.exceptions.Timeout:
            return "ERROR: API request timed out."

        except requests.exceptions.ConnectionError:
            return "ERROR: Cannot connect to API server."

        except requests.exceptions.HTTPError as error:
            status = error.response.status_code
            return f"ERROR: API HTTP {status}"

        except (ValueError, KeyError, IndexError, TypeError):
            return "ERROR: Invalid API response."

        except requests.exceptions.RequestException:
            return "ERROR: API request failed."

    def close(self):
        self.session.close()

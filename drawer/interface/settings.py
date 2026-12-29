import os
from pathlib import Path

from dotenv import set_key
from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Static, Select, Input, Button


ENV_PATH = Path(__file__).resolve().parents[2] / ".env"


class SettingsScreen(Screen):

    def __init__(self, engine):
        super().__init__()
        self.engine = engine

    def compose(self) -> ComposeResult:

        with VerticalScroll(id="settings_panel"):

            yield Static("DRAWER SETTINGS", id="settings_title")

            yield Static("AI PROVIDER")

            yield Select(
                [
                    ("Local AI", "local"),
                    ("Claude API", "claude"),
                    ("OpenRouter", "openrouter"),
                ],
                value=self.engine.provider,
                id="provider",
                allow_blank=False,
            )

            yield Static("CLAUDE API KEY")

            yield Input(
                value=os.getenv("ANTHROPIC_API_KEY", ""),
                placeholder="Enter Claude API key",
                password=True,
                id="claude_key",
            )

            yield Static("CLAUDE MODEL")

            yield Input(
                value=os.getenv(
                    "CLAUDE_MODEL",
                    "claude-sonnet-4-6"
                ),
                id="claude_model",
            )

            yield Static("OPENROUTER API KEY")

            yield Input(
                value=os.getenv("OPENROUTER_API_KEY", ""),
                placeholder="Enter OpenRouter API key",
                password=True,
                id="openrouter_key",
            )

            yield Static("OPENROUTER MODEL")

            yield Input(
                value=os.getenv(
                    "OPENROUTER_MODEL",
                    "openrouter/free"
                ),
                placeholder="openrouter/free",
                id="openrouter_model",
            )

            yield Static("LOCAL AI SERVER URL")

            yield Input(
                value=os.getenv(
                    "LOCAL_BASE_URL",
                    "http://127.0.0.1:1234/v1"
                ),
                id="local_url",
            )

            yield Static("LOCAL MODEL NAME")

            yield Input(
                value=os.getenv("LOCAL_MODEL", ""),
                id="local_model",
            )

            yield Static("LOCAL API KEY (OPTIONAL)")

            yield Input(
                value=os.getenv("LOCAL_API_KEY", "local"),
                password=True,
                id="local_key",
            )

            yield Static("MAX TOKENS")

            yield Input(
                value=os.getenv("MAX_TOKENS", "1024"),
                id="max_tokens",
            )

            yield Button("Save Settings", id="save")
            yield Button("Cancel", id="cancel")

    def on_button_pressed(self, event: Button.Pressed):

        if event.button.id == "cancel":
            self.dismiss(False)
            return

        if event.button.id != "save":
            return

        try:

            provider = self.query_one(
                "#provider", Select
            ).value

            values = {
                "AI_PROVIDER": str(provider),

                "ANTHROPIC_API_KEY": self.query_one(
                    "#claude_key", Input
                ).value.strip(),

                "CLAUDE_MODEL": self.query_one(
                    "#claude_model", Input
                ).value.strip(),

                "OPENROUTER_API_KEY": self.query_one(
                    "#openrouter_key", Input
                ).value.strip(),

                "OPENROUTER_MODEL": self.query_one(
                    "#openrouter_model", Input
                ).value.strip(),

                "LOCAL_BASE_URL": self.query_one(
                    "#local_url", Input
                ).value.strip(),

                "LOCAL_MODEL": self.query_one(
                    "#local_model", Input
                ).value.strip(),

                "LOCAL_API_KEY": self.query_one(
                    "#local_key", Input
                ).value.strip(),

                "MAX_TOKENS": self.query_one(
                    "#max_tokens", Input
                ).value.strip(),
            }

            if not values["MAX_TOKENS"].isdigit():
                raise ValueError(
                    "Max tokens must be a number."
                )

            if not values["LOCAL_BASE_URL"]:
                raise ValueError(
                    "Local server URL is required."
                )

            if provider == "local" and not values["LOCAL_MODEL"]:
                raise ValueError(
                    "Enter a local model name."
                )

            if provider == "claude":
                if not values["ANTHROPIC_API_KEY"]:
                    raise ValueError(
                        "Enter your Claude API key."
                    )

                if not values["CLAUDE_MODEL"]:
                    raise ValueError(
                        "Enter a Claude model name."
                    )

            if provider == "openrouter":
                if not values["OPENROUTER_API_KEY"]:
                    raise ValueError(
                        "Enter your OpenRouter API key."
                    )

                if not values["OPENROUTER_MODEL"]:
                    raise ValueError(
                        "Enter an OpenRouter model name."
                    )

            for key, value in values.items():
                set_key(str(ENV_PATH), key, value)

            self.engine.reload_config()

            self.app.notify(
                "Settings saved successfully!"
            )

            self.dismiss(True)

        except Exception as error:

            self.app.notify(
                f"Could not save settings: {error}",
                severity="error"
            )

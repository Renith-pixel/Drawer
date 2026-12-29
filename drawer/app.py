from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Header,
    Footer,
    Static,
    Input,
    Button,
    RichLog,
)
from rich.text import Text

from drawer.core.engine import DrawerEngine


class DrawerApp(App):

    TITLE = "DRAWER AI"
    SUB_TITLE = "Your personal AI assistant"

    CSS_PATH = "interface/theme.tcss"

    BINDINGS = [
        ("ctrl+c", "quit", "Exit"),
    ]

    def __init__(self):
        super().__init__()
        self.engine = DrawerEngine()

    def compose(self) -> ComposeResult:

        yield Header()

        with Horizontal(id="main"):

            with Vertical(id="sidebar"):
                yield Static("◆ DRAWER", id="logo")
                yield Static("WORKSPACE", classes="section")
                yield Button("New Chat", id="new_chat")
                yield Button("Settings", id="settings")
                yield Static("MODEL", classes="section")
                yield Static(
                    "● Provider: loading...",
                    id="model_status"
                )

            with Vertical(id="chat_area"):

                yield Static(
                    "Welcome to DRAWER",
                    id="welcome"
                )

                yield RichLog(
                    id="chat_log",
                    wrap=True,
                    markup=False,
                    highlight=True
                )

                with Horizontal(id="composer"):
                    yield Input(
                        placeholder="Message DRAWER...",
                        id="message_input"
                    )
                    yield Button("Send", id="send")

        yield Footer()

    def on_mount(self):

        status = self.query_one("#model_status", Static)

        status.update(
            f"● Provider: {self.engine.provider.upper()}"
        )

        self.query_one("#message_input", Input).focus()

    def on_button_pressed(self, event: Button.Pressed):

        if event.button.id == "send":
            self.run_worker(
                self.send_message(),
                group="chat",
                exclusive=True
            )

        elif event.button.id == "new_chat":
            self.engine.new_conversation()
            self.query_one("#chat_log", RichLog).clear()
            self.notify("New conversation started.")

        elif event.button.id == "settings":
            self.notify("Settings coming soon!")

    def on_input_submitted(self, event: Input.Submitted):

        if event.input.id == "message_input":
            self.run_worker(
                self.send_message(),
                group="chat",
                exclusive=True
            )

    async def send_message(self):

        message_input = self.query_one(
            "#message_input", Input
        )

        chat_log = self.query_one(
            "#chat_log", RichLog
        )

        send_button = self.query_one(
            "#send", Button
        )

        new_chat_button = self.query_one(
            "#new_chat", Button
        )

        message = message_input.value.strip()

        if not message:
            return

        # Show the user's message
        chat_log.write(
            Text(f"YOU: {message}", style="bold cyan")
        )

        message_input.value = ""

        # Prevent duplicate requests
        message_input.disabled = True
        send_button.disabled = True
        new_chat_button.disabled = True

        chat_log.write(
            Text("DRAWER: Thinking...", style="bold magenta")
        )

        try:

            answer = await self.engine.generate(message)

            # Remove the temporary thinking message
            chat_log.clear()

            # Restore previous conversation display
            # from the engine's context
            for item in self.engine.context.get_messages():

                if item["role"] == "user":
                    chat_log.write(
                        Text(
                            f"YOU: {item['content']}",
                            style="bold cyan"
                        )
                    )

                elif item["role"] == "assistant":
                    chat_log.write(
                        Text(
                            f"DRAWER: {item['content']}",
                            style="bold magenta"
                        )
                    )

        except Exception as error:

            chat_log.write(
                Text(
                    f"DRAWER ERROR: {type(error).__name__}: {error}",
                    style="bold red"
                )
            )

            self.notify(
                "Something went wrong. Check your API settings.",
                severity="error"
            )

        finally:

            message_input.disabled = False
            send_button.disabled = False
            new_chat_button.disabled = False

            message_input.focus()

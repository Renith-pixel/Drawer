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

class DrawerApp(App):

    TITLE = "DRAWER AI"
    SUB_TITLE = "Your personal AI assistant"

    CSS_PATH = "interface/theme.tcss"

    BINDINGS = [
        ("ctrl+c", "quit", "Exit"),
    ]

    def compose(self) -> ComposeResult:

        yield Header()

        with Horizontal(id="main"):

            with Vertical(id="sidebar"):
                yield Static("◆ DRAWER", id="logo")
                yield Static("WORKSPACE", classes="section")
                yield Button("New Chat", id="new_chat")
                yield Button("Settings", id="settings")
                yield Static("MODEL", classes="section")
                yield Static("● No model connected", id="model_status")

            with Vertical(id="chat_area"):

                yield Static(
                    "Welcome to DRAWER",
                    id="welcome"
                )

                yield RichLog(
                    id="chat_log",
                    wrap=True,
                    markup=True,
                    highlight=True
                )

                with Horizontal(id="composer"):
                    yield Input(
                        placeholder="Message DRAWER...",
                        id="message_input"
                    )
                    yield Button("Send", id="send")

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed):

        if event.button.id == "send":
            self.send_message()

        elif event.button.id == "new_chat":
            self.query_one("#chat_log", RichLog).clear()

        elif event.button.id == "settings":
            self.notify("Settings coming soon!")

    def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "message_input":
            self.send_message()

    def send_message(self):

        message_input = self.query_one("#message_input", Input)
        chat_log = self.query_one("#chat_log", RichLog)

        message = message_input.value.strip()

        if not message:
            return

        chat_log.write(f"[bold cyan]YOU:[/bold cyan] {message}")
        chat_log.write(
            "[bold magenta]DRAWER:[/bold magenta] AI engine coming soon."
        )

        message_input.value = ""
        message_input.focus()

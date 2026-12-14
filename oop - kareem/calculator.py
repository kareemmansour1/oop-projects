"""Graphical calculator built with OOP and Tkinter."""

import math
import tkinter as tk
from abc import ABC, abstractmethod


# ---------- Operations (abstraction + inheritance + polymorphism) ----------
class Operation(ABC):
    symbol = ""

    @abstractmethod
    def execute(self, a: float, b: float) -> float:
        """Apply the operation to two numbers."""


class Add(Operation):
    symbol = "+"

    def execute(self, a, b):
        return a + b


class Subtract(Operation):
    symbol = "−"

    def execute(self, a, b):
        return a - b


class Multiply(Operation):
    symbol = "×"

    def execute(self, a, b):
        return a * b


class Divide(Operation):
    symbol = "÷"

    def execute(self, a, b):
        if b == 0:
            raise ZeroDivisionError
        return a / b


# ---------- Logic (encapsulation) ----------
class Calculator:
    MAX_DIGITS = 15
    ERROR = "Error"

    def __init__(self):
        self._operations = {op.symbol: op for op in (Add(), Subtract(), Multiply(), Divide())}
        self.clear()

    @property
    def display(self) -> str:
        return self._current

    @property
    def history(self) -> str:
        return self._history

    def clear(self):
        self._current = "0"
        self._previous = None
        self._pending = None
        self._new_entry = True
        self._history = ""
        self._computed = False  # result of √ or %, replaced by typing

    def input_digit(self, digit: str):
        self._start_fresh_if_needed()
        if self._new_entry or self._computed or self._current == "0":
            self._current = digit
        elif self._current == "-0":
            self._current = "-" + digit
        elif sum(c.isdigit() for c in self._current) < self.MAX_DIGITS:
            self._current += digit
        self._new_entry = self._computed = False

    def input_dot(self):
        self._start_fresh_if_needed()
        if self._new_entry or self._computed:
            self._current = "0."
            self._new_entry = self._computed = False
        elif "." not in self._current and "e" not in self._current:
            self._current += "."

    def set_operation(self, symbol: str):
        if self._current == self.ERROR:
            return
        # Chain operations: 2 + 3 × ... calculates 2 + 3 first
        if self._pending and not self._new_entry:
            if not self._apply():
                return
        self._previous = float(self._current)
        self._pending = self._operations[symbol]
        self._history = f"{self._format(self._previous)} {symbol}"
        self._new_entry = True
        self._computed = False

    def equals(self):
        if not self._pending or self._current == self.ERROR:
            return
        expression = (f"{self._format(self._previous)} {self._pending.symbol} "
                      f"{self._format(float(self._current))} =")
        self._apply()
        self._history = expression
        self._pending = None
        self._computed = False

    def toggle_sign(self):
        if self._current == self.ERROR:
            return
        if self._new_entry and self._pending:
            self._current, self._new_entry = "-0", False
        elif self._current.startswith("-"):
            self._current = self._current[1:]
        elif self._current != "0":
            self._current = "-" + self._current

    def percent(self):
        if self._current == self.ERROR:
            return
        value = float(self._current) / 100
        # 200 + 10% means 200 + 20
        if self._pending and self._pending.symbol in ("+", "−"):
            value *= self._previous
        self._current = self._format(value)
        self._new_entry, self._computed = False, True

    def square_root(self):
        if self._current == self.ERROR:
            return
        value = float(self._current)
        if value < 0:
            self._fail()
            return
        self._current = self._format(math.sqrt(value))
        self._new_entry, self._computed = False, True

    def backspace(self):
        if self._current == self.ERROR:
            self.clear()
        elif not self._new_entry:
            self._current = self._current[:-1]
            if self._current in ("", "-"):
                self._current = "0"

    # --- private helpers ---
    def _start_fresh_if_needed(self):
        # Typing after "=" or an error starts a new calculation
        if self._current == self.ERROR or (not self._pending and self._history.endswith("=")):
            self.clear()

    def _apply(self) -> bool:
        try:
            result = self._pending.execute(self._previous, float(self._current))
            if not math.isfinite(result):
                raise OverflowError
        except (ZeroDivisionError, OverflowError):
            self._fail()
            return False
        self._current = self._format(result)
        self._new_entry = True
        return True

    def _fail(self):
        self.clear()
        self._current = self.ERROR

    @staticmethod
    def _format(value: float) -> str:
        if value == 0:
            return "0"
        return f"{value:.12g}"


# ---------- GUI ----------
class CalculatorApp(tk.Tk):
    BG = "#0a0e1a"
    COLORS = {
        "digit": ("#1b2236", "#2a3454"),
        "function": ("#2d3650", "#414d70"),
        "operator": ("#7c3aed", "#9461f5"),
        "equal": ("#00b4d8", "#00d4ff"),
    }
    LAYOUT = [
        ["C", "⌫", "%", "÷"],
        ["7", "8", "9", "×"],
        ["4", "5", "6", "−"],
        ["1", "2", "3", "+"],
        ["±", "0", ".", "="],
        ["√"],
    ]

    def __init__(self):
        super().__init__()
        self.calculator = Calculator()
        self.title("OOP Calculator")
        self.geometry("340x540")
        self.minsize(300, 480)
        self.configure(bg=self.BG)
        self._build_display()
        self._build_buttons()
        self._bind_keys()
        self._refresh()

    def _build_display(self):
        frame = tk.Frame(self, bg=self.BG, padx=14, pady=14)
        frame.pack(fill="x")
        self.history_label = tk.Label(frame, anchor="e", bg=self.BG,
                                      fg="#8b93ad", font=("Segoe UI", 13))
        self.history_label.pack(fill="x")
        self.display_label = tk.Label(frame, anchor="e", bg=self.BG,
                                      fg="white", font=("Segoe UI", 36, "bold"))
        self.display_label.pack(fill="x")

    def _build_buttons(self):
        frame = tk.Frame(self, bg=self.BG, padx=8, pady=8)
        frame.pack(fill="both", expand=True)

        for r, row in enumerate(self.LAYOUT):
            frame.rowconfigure(r, weight=1, uniform="row")
            for c, text in enumerate(row):
                self._make_button(frame, text).grid(
                    row=r, column=c, columnspan=4 if len(row) == 1 else 1,
                    sticky="nsew", padx=4, pady=4)

        for c in range(4):
            frame.columnconfigure(c, weight=1, uniform="col")

    def _make_button(self, parent, text):
        if text.isdigit() or text == ".":
            kind = "digit"
        elif text == "=":
            kind = "equal"
        elif text in "÷×−+":
            kind = "operator"
        else:
            kind = "function"
        normal, hover = self.COLORS[kind]

        # A Label is used as a button so the colors also work on macOS
        button = tk.Label(parent, text=text, bg=normal, fg="white",
                          font=("Segoe UI", 18), cursor="hand2")
        button.bind("<Button-1>", lambda e: self.press(text))
        button.bind("<Enter>", lambda e: button.config(bg=hover))
        button.bind("<Leave>", lambda e: button.config(bg=normal))
        return button

    def _bind_keys(self):
        self.bind("<Key>", self._on_key)

    def _on_key(self, event):
        aliases = {"*": "×", "/": "÷", "-": "−", "=": "="}
        special = {"Return": "=", "KP_Enter": "=", "BackSpace": "⌫", "Escape": "C"}
        key = special.get(event.keysym) or aliases.get(event.char, event.char)
        if key and (key in "0123456789.+−×÷=%⌫C"):
            self.press(key)

    def press(self, key: str):
        calc = self.calculator
        actions = {
            "C": calc.clear,
            "⌫": calc.backspace,
            "%": calc.percent,
            "±": calc.toggle_sign,
            "√": calc.square_root,
            ".": calc.input_dot,
            "=": calc.equals,
        }
        if key.isdigit():
            calc.input_digit(key)
        elif key in ("+", "−", "×", "÷"):
            calc.set_operation(key)
        else:
            actions[key]()
        self._refresh()

    def _refresh(self):
        text = self.calculator.display
        size = 36 if len(text) <= 10 else 26 if len(text) <= 15 else 20
        self.display_label.config(text=text, font=("Segoe UI", size, "bold"))
        self.history_label.config(text=self.calculator.history)


if __name__ == "__main__":
    CalculatorApp().mainloop()

# -*- coding: utf-8 -*-
#
# Copyright © Spyder Project Contributors
# Licensed under the terms of the MIT License


"""
Tests for codeeditor.py
"""

# guitest: show

from qtpy.QtCore import QTimer
from qtpy.QtWidgets import QApplication

from guidata.configtools import get_icon
from guidata.env import execenv
from guidata.qthelpers import qt_app_context
from guidata.widgets.console import Console


def test_console():
    """Test Console widget."""
    with qt_app_context(exec_loop=True):
        widget = Console(debug=False, multithreaded=True)
        widget.resize(800, 600)
        widget.setWindowTitle("Console")
        widget.setWindowIcon(get_icon("guidata.svg"))
        widget.show()
        execenv.print("OK")


def test_console_output_is_deferred():
    """Output written from the GUI thread is shown once back in the event loop

    Showing it immediately processed the pending events, which crashed the
    application when the output was written while a widget was being painted.
    """
    with qt_app_context(exec_loop=True):
        # Process the events left by previous tests (e.g. closing their widgets)
        QApplication.processEvents()
        console = Console(debug=False, multithreaded=False)
        try:
            fired = []
            QTimer.singleShot(0, lambda: fired.append(True))
            console.interpreter.stderr_write.write("Deferred warning\n")
            assert not fired, "Writing output processed the pending events"
            assert "Deferred warning" not in console.toPlainText()
            QApplication.processEvents()
            assert "Deferred warning" in console.toPlainText()
        finally:
            console.exit_interpreter()


def test_console_output_precedes_prompt():
    """The output of a command is written before the next prompt"""
    with qt_app_context(exec_loop=True):
        # Process the events left by previous tests (e.g. closing their widgets)
        QApplication.processEvents()
        console = Console(debug=False, multithreaded=False)
        try:
            console.run_command("print('Command output')", history=False)
            text = console.toPlainText()
            # The output follows the prompt of the command, before the next prompt
            assert ">>> Command output\n" in text
            assert text.rstrip().endswith(">>>")
        finally:
            console.exit_interpreter()


if __name__ == "__main__":
    test_console()

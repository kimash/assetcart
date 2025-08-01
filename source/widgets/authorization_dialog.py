"""Module for authorization dialog."""

from Qt import QtWidgets


class AuthorizationDialog(QtWidgets.QDialog):
    """Dialog to request JIRA ticket from user in order to copy secure assets."""

    _DEFAULT_MESSAGE = 'Please provide the JIRA ticket key for this project.'
    _BAD_INPUT_MESSAGE = 'Invalid data provided. Please re-enter JIRA ticket key.'

    def __init__(self, parent=None):
        super(AuthorizationDialog, self).__init__(parent=parent)
        self.setWindowTitle('Secure Asset Authorization')
        self.setModal(True)

        self.message_label = QtWidgets.QLabel(self._DEFAULT_MESSAGE)

        self.ticket_field = QtWidgets.QLineEdit(self)

        ok_button = QtWidgets.QPushButton('OK', parent=self)
        ok_button.setDefault(True)

        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setVerticalSpacing(10)
        layout.addWidget(self.message_label, 0, 0, 1, -1)
        layout.addWidget(QtWidgets.QLabel('JIRA ticket:'), 1, 0)
        layout.addWidget(self.ticket_field, 1, 1, 1, 2)
        layout.addWidget(ok_button, 2, 2)
        self.setLayout(layout)

        ok_button.clicked.connect(self.accept)

    def exec_(self):
        """str: JIRA ticket key retrieved from user input."""
        super(AuthorizationDialog, self).exec_()
        return self.ticket_field.text().upper()

    def clear_ticket(self):
        """Clear ticket field."""
        self.ticket_field.clear()

    def set_bad_input_state(self):
        """Set message requiring user to re-enter data."""
        self.message_label.setText(self._BAD_INPUT_MESSAGE)

    def reset_state(self):
        """Reset to default message and clear all data from fields."""
        self.message_label.setText(self._DEFAULT_MESSAGE)
        self.clear_ticket()

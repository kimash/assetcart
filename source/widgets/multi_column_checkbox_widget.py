"""Module for multi column checkbox widget."""

from Qt import QtWidgets, QtCore


class MultiColumnCheckboxWidget(QtWidgets.QWidget):
    """Widget for displaying an arbitrary number of checkboxes.
    
    Signals:
        option_selected (<QtCore.Signal>[str, bool]): Signal emitted when a checkbox changes state.
        
    """

    option_selected = QtCore.Signal(str, bool)

    def __init__(self, num_columns=2, parent=None):
        super(MultiColumnCheckboxWidget, self).__init__(parent)
        self._num_columns = num_columns

        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

    def load_options(self, options):
        """Create checkboxes for options provided.
        
        Args:
            options (list[str]): List of options to create checkboxes for.
            
        """
        if self.is_loaded():
            self.clear_options()
        
        index = 0

        while index < len(options):
            column = index % self._num_columns
            row = (index - column) / self._num_columns
            checkbox = QtWidgets.QCheckBox(options[index])
            self.layout().addWidget(checkbox, row, column)

            checkbox.stateChanged.connect(self.on_checkbox_checked)
            
            index += 1

    def is_loaded(self):
        """bool: True if layout contains any items, False otherwise."""
        return bool(self.layout().count())

    def clear_options(self):
        """Remove all checkboxes so that new options can be loaded."""
        for index in reversed(range(self.layout().count())):
            layout_item = self.layout().takeAt(index)
            checkbox = layout_item.widget()
            if checkbox:
                checkbox.deleteLater()
            del layout_item

    def on_checkbox_checked(self):
        """Emit option_selected signal when a checkbox changes state."""
        checkbox = self.sender()
        option = checkbox.text()
        is_checked = checkbox.isChecked()
        self.option_selected.emit(option, is_checked)

    def check_all(self, status=True):
        """Set all checkboxes to same value.
        
        Args:
            status (bool, optional): Check status.

        """
        for index in range(self.layout().count()):
            layout_item = self.layout().itemAt(index)

            checkbox = layout_item.widget()
            if not checkbox:
                continue

            checkbox.setChecked(status)

    def check_option(self, option, status=True):
        """Set matching checkbox to provided status.
        
        Args:
            option (str): Text of checkbox to find.
            status (bool, optional): Check status.

        """
        for index in range(self.layout().count()):
            layout_item = self.layout().itemAt(index)

            checkbox = layout_item.widget()
            if not checkbox:
                continue

            if checkbox.text() == option:
                checkbox.setChecked(status)
                return

    def get_selections(self):
        """list[str]: Get list of checked items."""
        selections = []
        
        for index in range(self.layout().count()):
            layout_item = self.layout().itemAt(index)

            checkbox = layout_item.widget()
            if not checkbox:
                continue
            
            if checkbox.isChecked():
                selections.append(checkbox.text())

        return selections

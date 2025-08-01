"""Module containing specialty classes and functions for use with widgets."""
from Qt import QtWidgets, QtCore


def create_group_box_for_widget(title, widget):
    """Create a group box around provided widget.
    
    Args:
        title (str): Group box title.
        widget (<QtWidgets.QWidget>): Widget to be enclosed within group box.
    
    Returns:
        <QtWidgets.QGroupBox>: Group box containing widget.

    """
    group_box = QtWidgets.QGroupBox(title)
    group_box.setAlignment(QtCore.Qt.AlignCenter)
    group_box.setLayout(QtWidgets.QHBoxLayout())
    group_box.layout().addWidget(widget)
    return group_box

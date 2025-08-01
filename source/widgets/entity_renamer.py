"""Module for EntityRenamer widget."""
from Qt import QtWidgets, QtCore, QtGui

from .. import constants


class EntityRenamer(QtWidgets.QWidget):
    """Widget to display shots available to rename and text fields to provide new names.

    Signals:
        entity_renamed (<QtCore.Signal>[str, str]): Signal emitted when an entity is renamed.

    """
    entity_renamed = QtCore.Signal(str, str)

    def __init__(self, parent=None):
        super(EntityRenamer, self).__init__(parent=parent)
        layout = QtWidgets.QFormLayout()
        layout.setVerticalSpacing(10)
        layout.setHorizontalSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self._entities = []

    def add_entity(self, entity, is_build=False):
        """Add entity to rename.
        
        Args:
            entity (str): Name of entity.
            is_build (bool, optional): If True, indicates that entity is an asset build. Defaults to False.

        """
        if entity == constants.ASSET_BUILDS_SEQUENCE:
            return

        if entity in self._entities:
            return

        self._entities.append(entity)
        self._entities.sort()
        index = self._entities.index(entity)

        editor = QtWidgets.QLineEdit()
        if is_build:
           regex = constants.ASSET_BUILD_REGEX
        else:
            regex = constants.SHOT_SEQ_REGEX
        validator = QtGui.QRegExpValidator(QtCore.QRegExp(regex), editor)
        editor.setValidator(validator)

        self.layout().insertRow(index, entity, editor)
        editor.editingFinished.connect(self.send_entity_renamed)

    def send_entity_renamed(self):
        """Send entity_renamed signal if text in editor is valid."""
        old_name = self.layout().labelForField(self.sender()).text()
        new_name = self.sender().text()
        self.entity_renamed.emit(old_name, new_name)
    
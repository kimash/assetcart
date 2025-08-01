"""Module containing classes for displaying assets and versions."""

from Qt import QtWidgets, QtCore


class EntityDisplay(QtWidgets.QWidget):

    entity_selected = QtCore.Signal(str)

    def __init__(self, button_icon, display_name, parent=None):
        super(EntityDisplay, self).__init__(parent)
        self.name_label = QtWidgets.QLabel(display_name, self)
        
        self.select_button = QtWidgets.QPushButton()
        self.select_button.setIcon(button_icon)
        self.select_button.setFlat(True)

        self.data_label = QtWidgets.QLabel()
        self.data_label.setObjectName('data_label')

        layout = QtWidgets.QHBoxLayout()
        layout.addWidget(self.select_button)
        layout.addWidget(self.name_label)
        layout.addWidget(self.data_label)
        layout.addStretch()
        self.setLayout(layout)

        self.select_button.clicked.connect(self.on_select_button_clicked)

    def on_select_button_clicked(self):
        self.entity_selected.emit(self.name_label.text())

    def get_name(self):
        return self.name_label.text()

    def set_data_text(self, text):
        self.data_label.setText(text)

    def get_data_text(self):
        return self.data_label.text()

    def connect_selection_signal(self, slot):
        self.entity_selected.connect(slot)


class AssetTypeDisplay(EntityDisplay):

    asset_type_selected = QtCore.Signal(str)

    def __init__(self, button_icon, display_name, parent=None):
        super(AssetTypeDisplay, self).__init__(button_icon, display_name, parent)
        # TODO: set color that corresponds to asset type - use property
        color_indicator = QtWidgets.QLabel()
        color_indicator.setFrameStyle(QtWidgets.QFrame.VLine | QtWidgets.QFrame.Plain)
        color_indicator.setLineWidth(4)
        self.layout().insertWidget(1, color_indicator)

    def on_select_button_clicked(self):
        self.asset_type_selected.emit(self.name_label.text())

    def connect_selection_signal(self, slot):
        self.asset_type_selected.connect(slot)


class AssetDisplay(EntityDisplay):

    version_selected = QtCore.Signal(str, tuple)

    def __init__(self, button_icon, display_name, asset_id, versions, parent=None):
        super(AssetDisplay, self).__init__(button_icon, display_name, parent)
        self._asset_id = asset_id

        self.version_selector = QtWidgets.QComboBox(self)
        self.layout().insertWidget(1, self.version_selector)

        for version in reversed(versions):
            self.version_selector.addItem(str(version[0]), version[1])

    def on_select_button_clicked(self):
        self.version_selected.emit(self.get_name(), self.get_selected_version())
    
    def get_selected_version(self):
        return int(self.version_selector.currentText()), self.version_selector.currentData()

    def get_asset_id(self):
        return self._asset_id

    def connect_selection_signal(self, slot):
        self.version_selected.connect(slot)

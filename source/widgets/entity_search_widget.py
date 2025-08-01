"""Module containing entity search widget for projects that exist on disk."""

from Qt import QtWidgets, QtCore

from . import search_result_field
from . import multi_column_checkbox_widget
from . import asset_selector
from . import widget_utils


class EntitySearchWidget(QtWidgets.QWidget):
    """Widget that searches ftrack entities and displays available assets.
    
    Signals:
        project_search_requested (<QtCore.Signal>[str]): Signal requesting a project search.
        project_selected (<QtCore.Signal>[str]): Signal indicating that a project selection.
        sequence_selected (<QtCore.Signal>[str, str]): Signal indicating sequence selection - contains name and id.
        shot_selected (<QtCore.Signal>[str]): Signal indicating shot selection.
        assets_added (<QtCore.Signal>[dict]): Signal indicating asset selection.

    """

    project_search_requested = QtCore.Signal(str)
    project_selected = QtCore.Signal(str)
    sequence_selected = QtCore.Signal(str, str)
    shot_selected = QtCore.Signal(str)
    assets_added = QtCore.Signal(dict)

    def __init__(self, parent=None):
        """Assemble components of widget.

        Args:
            parent (<QtWidgets.QWidget>): Parent widget.

        """
        super(EntitySearchWidget, self).__init__(parent=parent)

        self.source_job_field = search_result_field.SearchResultField(self)

        self.sequence_menu = QtWidgets.QComboBox(self)

        self.shot_menu = QtWidgets.QComboBox(self)

        self.asset_type_selector = multi_column_checkbox_widget.MultiColumnCheckboxWidget(3, self)
        asset_type_group_box = widget_utils.create_group_box_for_widget('Asset Types', self.asset_type_selector)

        self.asset_selector = asset_selector.AssetSelector(parent=self)

        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(10)
        layout.addWidget(QtWidgets.QLabel('Source Job'), 0, 0)
        layout.addWidget(self.source_job_field, 0, 1)
        layout.addWidget(QtWidgets.QLabel('Sequence'), 1, 0)
        layout.addWidget(self.sequence_menu, 1, 1)
        layout.addWidget(QtWidgets.QLabel('Build | Shot'), 2, 0)
        layout.addWidget(self.shot_menu, 2, 1)
        layout.addWidget(asset_type_group_box, 3, 0, 1, 2)
        layout.addWidget(self.asset_selector, 4, 0, 1, -1)
        layout.setRowMinimumHeight(4, 500)
        layout.setColumnStretch(1, 2)
        self.setLayout(layout)

        self.source_job_field.search_requested.connect(self.request_project_search)
        self.source_job_field.result_selected.connect(self.on_search_result_selected)
        self.sequence_menu.currentIndexChanged.connect(self.on_sequence_changed)
        self.shot_menu.currentIndexChanged.connect(self.on_shot_changed)
        self.asset_type_selector.option_selected.connect(self.asset_selector.filter_asset_type)
        self.asset_selector.assets_selected.connect(self.on_assets_selected)

    def request_project_search(self, search_term):
        """Emit project_search_requested signal.
        
        Args:
            search_term (str): Search term used to find source project options.

        """
        self.project_search_requested.emit(search_term)

    def on_search_result_selected(self, project_name):
        """Emit project_selected signal and clear sequence_menu when user selects a project.
        
        Args:
            project_name (str): Name of project that user selected from source_job_field.

        """
        self.project_selected.emit(project_name)
        self.clear_sequence_menu()

    def on_sequence_changed(self, index):
        """Emit sequence_selected signal and clear shot_menu when the current sequence changes.
        
        Args:
            index (int): Current index of sequence_menu.

        """
        sequence_name = self.sequence_menu.currentText()
        if not sequence_name:
            return

        sequence_id = self.sequence_menu.itemData(index)
        self.sequence_selected.emit(sequence_name, sequence_id)
        self.clear_shot_menu()

    def on_shot_changed(self, index):
        """Emit shot_changed signal when current shot changes.
        
        Args:
            index (int): Current index of shot_menu.
            
        """
        shot_id = self.shot_menu.itemData(index)
        self.shot_selected.emit(shot_id)
        
        self.asset_type_selector.clear_options()
        self.asset_selector.clear_assets()

    def on_assets_selected(self, asset_data):
        """Emit assets_added signal with relevant data about selected assets.
        
        Args:
            asset_data (dict): Dictionary containing data about selected assets and their parent entities.

        """
        job = self.source_job_field.text()
        sequence = self.sequence_menu.currentText()
        shot = self.shot_menu.currentText()
        data = {job: {sequence: {shot: asset_data}}}
        self.assets_added.emit(data)
    
    @QtCore.Slot(object)
    def load_job_options(self, projects):
        """Fill completer for source_job_field upon receiving signal containing project names.
        
        Args:
            projects (list[str]): Project names returned by query.

        """
        self.source_job_field.update_completer(projects)

    @QtCore.Slot(object)
    def load_sequences(self, sequences):
        """Fill sequence_menu with sequence names and ids.

        Args:
            sequences (tuple[tuple[str, str]]): Sequence names and ids returned by query.

        """
        for sequence_name, sequence_id in sequences:
            self.sequence_menu.addItem(sequence_name, sequence_id)

    def clear_sequence_menu(self):
        """Clear data from sequence_menu."""
        self.sequence_menu.clear()

    @QtCore.Slot(object)
    def load_shots(self, shots):
        """Fill shot_menu with build/shot names and ids.

        Args:
            shots (tuple[tuple[str, str]]): Asset build/shot names and ids returned by query.

        """
        for shot_name, shot_id in shots:
            self.shot_menu.addItem(shot_name, shot_id)

    def clear_shot_menu(self):
        """Clear data from shot_menu."""
        self.shot_menu.clear()

    @QtCore.Slot(object)
    def load_asset_types(self, asset_types):
        """Clear any existing asset types from UI, then load new ones.
        
        Args:
            asset_types (list[str]): List of asset types to create checkboxes for.
            
        """
        self.asset_type_selector.load_options(asset_types)
        self.asset_type_selector.check_all()

    @QtCore.Slot(object)
    def load_assets(self, assets):
        """Fill asset_selector with data.
        
        Args:
            assets (dict): Dictionary containing relevant data about assets.

        """
        self.asset_selector.load_assets(assets)

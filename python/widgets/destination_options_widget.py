"""Widget for selecting copy options."""

import os

from Qt import QtWidgets, QtCore

from . import search_result_field
from . import multi_column_checkbox_widget
from . import entity_renamer
from . import widget_utils


class DestinationOptionsWidget(QtWidgets.QWidget):
    """Widget containing options for how to handle assets once copied to their destination.
    
    Signals:
        dest_project_search_requested (<QtCore.Signal>[str]): Signal ititiating a search for destination projects.
        sites_requested (<QtCore.Signal>[str]): Signal requesting sites for a selected project.
        sequence_renamed (<QtCore.Signal>[str, str]): Signal indicating that a sequence has been renamed.
        shot_renamed (<QtCore.Signal>[str, str]): Signal indicating that a shot or asset build has been renamed.

    """

    dest_project_search_requested = QtCore.Signal(str)
    sites_requested = QtCore.Signal(str)
    sequence_renamed = QtCore.Signal(str, str)
    shot_renamed = QtCore.Signal(str, str)

    START_VERSION_OPTIONS = ('Original', '1', '0')

    def __init__(self, parent=None):
        """Assemble DestinationOptionsWidget.
        
        Args:
            parent (<QtWidgets.QWidget>): Parent widget.

        """
        super(DestinationOptionsWidget, self).__init__(parent=parent)

        self.dest_job_field = search_result_field.SearchResultField(self)

        self.start_version_menu = QtWidgets.QComboBox(self)
        self.start_version_menu.addItems(self.START_VERSION_OPTIONS)

        self.latest_deps_radio_btn = QtWidgets.QRadioButton('Latest', self)
        self.exact_deps_radio_btn = QtWidgets.QRadioButton('Exact', self)

        self.site_selector = multi_column_checkbox_widget.MultiColumnCheckboxWidget(3, self)
        sites_group_box = widget_utils.create_group_box_for_widget('Destination Sites', self.site_selector)

        self.sequence_renamer = entity_renamer.EntityRenamer(self)
        sequence_renamer_group_box = widget_utils.create_group_box_for_widget('Rename Sequences', self.sequence_renamer)

        self.shot_renamer = entity_renamer.EntityRenamer(self)
        shot_renamer_group_box = widget_utils.create_group_box_for_widget('Rename Builds | Shots', self.shot_renamer)

        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(10)
        layout.addWidget(QtWidgets.QLabel('Destination Job'), 0, 0)
        layout.addWidget(self.dest_job_field, 0, 1, 1, 3)
        layout.addWidget(QtWidgets.QLabel('Start Version'), 1, 0)
        layout.addWidget(self.start_version_menu, 1, 1)
        layout.addWidget(QtWidgets.QLabel('Select Dependencies'), 2, 0)
        layout.addWidget(self.latest_deps_radio_btn, 2, 1)
        layout.addWidget(self.exact_deps_radio_btn, 2, 2)
        layout.addWidget(sites_group_box, 3, 0, 1, -1)
        layout.addWidget(sequence_renamer_group_box, 4, 0, 1, -1)
        layout.addWidget(shot_renamer_group_box, 5, 0, 1, -1)
        layout.setColumnStretch(3, 2)
        layout.setRowStretch(6, 2)
        self.setLayout(layout)

        self.dest_job_field.search_requested.connect(self.request_dest_project_search)
        self.dest_job_field.result_selected.connect(self.request_sites)
        self.sequence_renamer.entity_renamed.connect(self.send_sequence_renamed)
        self.shot_renamer.entity_renamed.connect(self.send_shot_renamed)

        self.latest_deps_radio_btn.setChecked(True)

    def request_dest_project_search(self, search_term):
        """Emit dest_project_search_requested signal.
        
        Args:
            search_term (str): Search term used to find destination project options.

        """
        self.dest_project_search_requested.emit(search_term)

    def request_sites(self, project_name):
        """Emit sites_requested signal.
        
        Args:
            project_name (str): Name of project to get sites from.

        """
        self.sites_requested.emit(project_name)
        self.site_selector.clear_options()

    def send_sequence_renamed(self, old_name, new_name):
        """Emit sequence_renamed signal.
        
        Args:
            old_name (str): Old sequence name.
            new_name (str): New sequence name.

        """
        self.sequence_renamed.emit(old_name, new_name)

    def send_shot_renamed(self, old_name, new_name):
        """Emit shot_renamed signal.
        
        Args:
            old_name (str): Old shot name.
            new_name (str): New shot name.
            
        """
        self.shot_renamed.emit(old_name, new_name)

    @QtCore.Slot(object)
    def load_dest_job_options(self, projects):
        """Fill completer for dest_job_field upon receiving signal containing project names.
        
        Args:
            projects (list[str]): Project names returned by query.

        """
        self.dest_job_field.update_completer(projects)

    @QtCore.Slot(list)
    def load_sites(self, site_names):
        """Load options for destination sites.
        
        Args:
            site_names (list[str]): Names of project sites.

        """
        self.site_selector.load_options(site_names)
        self.site_selector.check_option(os.getenv('LOCAL_SITE'))

    def add_sequence(self, sequence_name):
        """Add sequence to sequence_renamer.
        
        Args:
            sequence_name (str): Name of sequence to add.

        """
        self.sequence_renamer.add_entity(sequence_name)
    
    def add_shot(self, shot_name, is_build):
        """Add shot to shot_renamer.

        Args:
            shot_name (str): Name of shot to add.
            is_build (bool): If True, indicates that item is an asset build.
        
        """
        self.shot_renamer.add_entity(shot_name, is_build)

    def get_dest_project(self):
        """str: Get name of destination project from dest_job_field."""
        return self.dest_job_field.text()

    def is_latest_selected(self):
        """bool: True if latest_deps_radio_btn is selected."""
        return self.latest_deps_radio_btn.isChecked()

    def get_start_version(self):
        """int or NoneType: Version number to use for copied asset versions."""
        start_version = self.start_version_menu.currentText()
        if start_version == self.START_VERSION_OPTIONS[0]:
            return None
        return int(start_version)
    
    def get_selected_sites(self):
        """list: Get site selections for sending copied assets."""
        return self.site_selector.get_selections()

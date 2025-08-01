"""Widget that initiates ftrack searches and displays results."""

import sys
import copy
import itertools

from Qt import QtWidgets, QtCore

from .widgets import entity_search_widget
from .widgets import destination_options_widget
from .widgets import shopping_cart
from . import worker
from . import constants


class MainAppWindow(QtWidgets.QMainWindow):

    dependencies_requested = QtCore.Signal(list, bool)
    cart_confirmed = QtCore.Signal(dict)

    def __init__(self, parent=None):
        super(MainAppWindow, self).__init__(parent)
        self.setWindowTitle('Asset Cart')

        self.search_widget = entity_search_widget.EntitySearchWidget(self)

        self.dest_options_widget = destination_options_widget.DestinationOptionsWidget(self)

        layout = QtWidgets.QGridLayout()
        layout.setHorizontalSpacing(20)
        layout.addWidget(self.search_widget, 0, 0)
        layout.addWidget(self.dest_options_widget, 0, 1)

        # QMainWindow requires a central widget.
        central_widget = QtWidgets.QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        self.shopping_cart = shopping_cart.ShoppingCart(self)
        shopping_cart_window = QtWidgets.QDockWidget('Shopping Cart')
        shopping_cart_window.setWidget(self.shopping_cart)
        shopping_cart_window.setAllowedAreas(QtCore.Qt.RightDockWidgetArea)
        shopping_cart_window.setFeatures(QtWidgets.QDockWidget.DockWidgetFloatable)
        self.addDockWidget(QtCore.Qt.RightDockWidgetArea, shopping_cart_window)

        # Set up workers and threads.
        self.query_thread = QtCore.QThread()
        self.query_worker = worker.QueryWorker()
        self.query_worker.moveToThread(self.query_thread)

        self.search_widget.project_search_requested.connect(self.query_worker.search_projects)
        self.search_widget.project_selected.connect(self.query_worker.get_sequences)
        self.search_widget.sequence_selected.connect(self.query_worker.get_shots)
        self.search_widget.shot_selected.connect(self.query_worker.get_assets)
        self.search_widget.assets_added.connect(self.on_assets_added)
        self.search_widget.assets_added.connect(self.shopping_cart.load_assets)

        self.dest_options_widget.dest_project_search_requested.connect(self.query_worker.search_local_projects)
        self.dest_options_widget.sites_requested.connect(self.query_worker.get_project_sites)
        self.dest_options_widget.sequence_renamed.connect(self.shopping_cart.rename_entity)
        self.dest_options_widget.shot_renamed.connect(self.shopping_cart.rename_entity)
        
        self.query_worker.projects_returned.connect(self.search_widget.load_job_options)
        self.query_worker.local_projects_returned.connect(self.dest_options_widget.load_dest_job_options)
        self.query_worker.sites_returned.connect(self.dest_options_widget.load_sites)
        self.query_worker.sequences_returned.connect(self.search_widget.load_sequences)
        self.query_worker.shots_returned.connect(self.search_widget.load_shots)
        self.query_worker.filters_returned.connect(self.search_widget.load_asset_types)
        self.query_worker.assets_returned.connect(self.search_widget.load_assets)
        self.query_worker.dependencies_returned.connect(self.shopping_cart.load_dependencies)

        self.shopping_cart.assets_selected.connect(self.confirm_cart)

        self.dependencies_requested.connect(self.query_worker.get_dependencies)

        self.query_thread.start()

    def stop_thread(self):
        """Shut down query thread."""
        if self.query_thread.isRunning():
            self.query_thread.quit()
            self.query_thread.wait()

    def on_assets_added(self, data):
        """Update relevant UI components and request dependencies when a user selects assets from search_widget.
        
        Args:
            data (dict): Dictionary containing data about selected assets and their parent entities.

        """
        version_ids = []

        for project in data:
            for sequence in data.get(project, {}):
                self.dest_options_widget.add_sequence(sequence)
                is_build = sequence == constants.ASSET_BUILDS_SEQUENCE
                
                shot_data = data.get(project, {}).get(sequence, {})
                for shot in shot_data:
                    self.dest_options_widget.add_shot(shot, is_build)
                    
                    asset_data = itertools.chain.from_iterable(shot_data.get(shot, {}).values())
                    for asset in asset_data:
                        versions = asset.get('versions', [])
                        for version in versions:
                            version_ids.append(version[1])

        use_latest = self.dest_options_widget.is_latest_selected()
        self.dependencies_requested.emit(version_ids, use_latest)

    def confirm_cart(self, data):
        """Update shopping cart data with additional data required for copying. Emit cart_confirmed signal.
        
        Args:
            data (dict): Shopping cart data.

        """
        dest_project = self.dest_options_widget.get_dest_project()
        if not dest_project:
            return
        
        data = copy.deepcopy(data)
        data['dest_project'] = dest_project
        data['sites'] = self.dest_options_widget.get_selected_sites()
        data['start_version'] = self.dest_options_widget.get_start_version()
        
        self.cart_confirmed.emit(data)


def main():
    app = QtWidgets.QApplication()
    window = MainAppWindow()
    app.lastWindowClosed.connect(window.stop_thread)
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

"""Module for asset selector widget."""

from Qt import QtWidgets, QtCore, QtGui

from .. import constants
from . import asset_display_widgets


class AssetSelector(QtWidgets.QWidget):

    assets_selected = QtCore.Signal(dict)

    def __init__(self, icon_path=constants.ADD_ICON_PATH, parent=None):
        super(AssetSelector, self).__init__(parent)

        self.button_icon = QtGui.QIcon()
        self.button_icon.addFile(icon_path, QtCore.QSize(16, 16))

        self.select_all_button = QtWidgets.QPushButton(self.button_icon, 'All')
        self.select_all_button.setFlat(True)

        self.asset_viewer = QtWidgets.QTreeWidget(self)
        self.asset_viewer.setSizeAdjustPolicy(QtWidgets.QAbstractScrollArea.AdjustToContents)
        self.asset_viewer.setColumnCount(2)
        self.asset_viewer.setColumnHidden(1, True)
        self.asset_viewer.setHeaderHidden(True)
        self.asset_viewer.setRootIsDecorated(False)

        layout = QtWidgets.QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(10)
        layout.addWidget(self.select_all_button, 0, 0)
        layout.addWidget(self.asset_viewer, 1, 0, 1, 4)
        self.setLayout(layout)

        self.setMinimumWidth(400)

        self.select_all_button.clicked.connect(self.select_all)

    def load_assets(self, data, parent_item=None):
        """Recursively load asset, task type, and parent entity data into asset_viewer.
        
        Args:
            data (dict): Nested dict containing structure of assets, task types, and sometimes parent entities.
            parent_item (QtWidgets.QTreeWidgetItem or NoneType, optional): Parent item in which to nest data.

        """
        for item_name, subdata in data.items():
            if isinstance(subdata, list):
                item = self.add_asset_type(item_name, parent_item)
                for asset in subdata:
                    self.add_asset(asset['name'], asset['id'], asset['versions'], item)
            elif isinstance(subdata, dict):
                item = self.add_entity(item_name, parent_item)
                self.load_assets(subdata, item)

        self.organize_content()

    def organize_content(self):
        """Sort and expand content in asset_viewer."""
        self.asset_viewer.sortItems(1, QtCore.Qt.AscendingOrder)
        self.asset_viewer.expandAll()
    
    def clear_assets(self):
        """Remove all assets from asset_viewer."""
        self.asset_viewer.clear()
    
    def get_or_create_top_level_item(self, item_name):
        """Find top level item matching item_name, or create it if it doesn't exist.
        
        Args:
            item_name (str): Name of top level item to find.

        Returns:
            QtWidgets.QTreeWidgetItem: Top level item that was retrieved or created.

        """
        matches = self.asset_viewer.findItems(item_name, QtCore.Qt.MatchFixedString, 1)
        for item in matches:
            if not item.parent():
                return item

        item = self.create_item(item_name)
        self.asset_viewer.addTopLevelItem(item)
        return item

    def get_or_create_child_item(self, parent_item, child_name):
        """Find child item with provided name, or create it if it doesn't exist.
        
        Args:
            parent_item (QtWidgets.QTreeWidgetItem): Parent item to check.
            child_name (str): Name of child item to find or create.

        Returns:
            QtWidgets.QTreeWidgetItem: Child item that was retrieved or created.

        """
        for child_index in range(parent_item.childCount()):
            child_item = parent_item.child(child_index)
            if child_item.text(1) == child_name:
                return child_item

        child_item = self.create_item(child_name)
        parent_item.addChild(child_item)
        return child_item
    
    def create_item(self, item_name):
        """Create item with provided name.
        
        Args:
            item_name (str): Name of item to create.

        Returns:
            QtWidgets.QTreeWidgetItem: Item that was created.

        """
        item = QtWidgets.QTreeWidgetItem()
        item.setFlags(QtCore.Qt.ItemIsEnabled)
        item.setText(1, item_name)
        return item
    
    def get_display_widget(self, item):
        """Get display widget for a given item in the asset_viewer tree.

        Args:
            item (QtWidgets.QTreeWidgetItem): Item in asset_viewer.
        
        Returns:
            asset_display_widgets.EntityDisplay or NoneType: Display widget if present, NoneType otherwise.
            
        """
        return self.asset_viewer.itemWidget(item, 0)    

    def create_entity_display(self, item, entity_name):
        """Create display widget for entity.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Item in asset_viewer.
            entity_name (str): Name of entity.

        """
        self._create_display_widget(item, self.on_entity_selected, asset_display_widgets.EntityDisplay, entity_name)
    
    def create_asset_type_display(self, item, type_name):
        """Create display widget for asset type.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Item in asset_viewer.
            type_name (str): Name of asset type.
            
        """
        self._create_display_widget(
            item, self.on_asset_type_selected, asset_display_widgets.AssetTypeDisplay, type_name
        )

    def create_asset_display(self, item, asset_name, asset_id, versions):
        """Create display widget for asset.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Item in asset_viewer.
            asset_name (str): Name of asset.
            asset_id (str): Id of asset.
            versions (list[tuple]): List of tuples containing version data.
            
        """
        self._create_display_widget(
            item, self.on_version_selected, asset_display_widgets.AssetDisplay, asset_name, asset_id, versions
        )

    def _create_display_widget(self, item, slot, widget_class, *widget_args):
        display_widget = widget_class(self.button_icon, *widget_args)
        self.asset_viewer.setItemWidget(item, 0, display_widget)
        display_widget.connect_selection_signal(slot)
        return display_widget

    def add_entity(self, entity_name, parent_item=None):
        """Add entity data to asset_viewer.
        
        Args:
            entity_name (str): Name of entity.
            parent_item (QtWidgets.QTreeWidgetItem, optional): Parent item in asset_viewer.

        Returns:
            QtWidgets.QTreeWidgetItem: Item containing entity data.

        """
        return self._add_content(self.create_entity_display, entity_name, parent_item)

    def add_asset_type(self, type_name, parent_item=None):
        """Add asset type data to asset_viewer.
        
        Args:
            type_name (str): Name of asset type.
            parent_item (QtWidgets.QTreeWidgetItem, optional): Parent item in asset_viewer.

        Returns:
            QtWidgets.QTreeWidgetItem: Item containing asset type data.
            
        """
        return self._add_content(self.create_asset_type_display, type_name, parent_item)

    def _add_content(self, creation_function, display_name, parent_item=None):
        if parent_item:
            item = self.get_or_create_child_item(parent_item, display_name)
        else:
            item = self.get_or_create_top_level_item(display_name)

        if not self.get_display_widget(item):
            creation_function(item, display_name)

        return item

    def add_asset(self, asset_name, asset_id, versions, asset_type_item):
        """Add asset data to asset_viewer.
        
        Args:
            asset_name (str): Name of asset.
            asset_id (str): Id of asset in ftrack.
            versions (list[tuple]): List of tuples containing version data (version_number, version_id).
            asset_type_item (QtWidgets.QTreeWidgetItem): Parent item in asset_viewer containing data about asset type.

        """
        asset_item = self.get_or_create_child_item(asset_type_item, asset_name)
        self.create_asset_display(asset_item, asset_name, asset_id, versions)

    def on_entity_selected(self):
        pass

    def on_asset_type_selected(self, type_name):
        """Collect data for selected asset type and associated assets. Emit assets_selected signal.
        
        Args:
            type_name (str): Name of asset type.

        """
        sender = self.sender()
        type_item = self.asset_viewer.itemAt(sender.pos())

        assets = []
        for child_index in range(type_item.childCount()):
            asset_item = type_item.child(child_index)
            asset_data = self.get_asset_data(asset_item)
            assets.append(asset_data)
        
        data = {type_name: assets}
        self.assets_selected.emit(data)

    def on_version_selected(self, asset_name, version):
        """Collect data for selected asset and version. Emit assets_selected signal.
        
        Args:
            asset_name (str): Name of asset.
            version (tuple): Tuple containing data about selected version.
            
        """
        sender = self.sender()
        asset_item = self.asset_viewer.itemAt(sender.pos())
        
        asset_data = {
            'id': sender.get_asset_id(),
            'name': asset_name,
            'versions': [version]
        }

        type_item = asset_item.parent()
        type_name = type_item.text(1)

        data = {type_name: [asset_data]}
        self.assets_selected.emit(data)

    def filter_asset_type(self, asset_type, make_visible):
        """Filter items in asset_viewer by asset type.
        
        Args:
            asset_type (str): Asset type to filter by.
            make_visible (bool): Show or hide items based on value.

        """
        matches = self.asset_viewer.findItems(asset_type, QtCore.Qt.MatchFixedString|QtCore.Qt.MatchRecursive, 1)
        for match in matches:
            display_widget = self.get_display_widget(match)
            display_widget.setVisible(make_visible)
            match.setHidden(not make_visible)

    def select_all(self):
        """Collect data for all items in asset_viewer and emit assets_selected signal."""
        iterator = QtWidgets.QTreeWidgetItemIterator(
            self.asset_viewer,
            flags=QtWidgets.QTreeWidgetItemIterator.NotHidden|QtWidgets.QTreeWidgetItemIterator.HasChildren
        )

        selections = {}
        while iterator.value():
            item = iterator.value()
            assets = []
            for child_index in range(item.childCount()):
                asset_item = item.child(child_index)
                asset_data = self.get_asset_data(asset_item)
                assets.append(asset_data)
                selections[item.text(1)] = assets
            iterator += 1

        self.assets_selected.emit(selections)

    def get_asset_data(self, item):
        """Get asset data for asset item.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Item containing asset data in asset_viewer.

        Returns:
            dict: Asset data formatted as a dict.
            
        """
        display_widget = self.get_display_widget(item)
                
        return {'id': display_widget.get_asset_id(),
                'name': display_widget.get_name(),
                'versions': [display_widget.get_selected_version()]}

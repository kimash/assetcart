"""Module for shopping cart widget."""

from Qt import QtWidgets, QtCore

from .. import constants
from . import asset_selector


class ShoppingCart(asset_selector.AssetSelector):

    def __init__(self, parent=None):
        super(ShoppingCart, self).__init__(constants.REMOVE_ICON_PATH, parent)

        self.confirm_button = QtWidgets.QPushButton('Confirm')
        self.layout().addWidget(self.confirm_button, 0, 3)
        self.layout().setContentsMargins(15, 15, 15, 15)

        self.confirm_button.clicked.connect(self.confirm_cart)

    def load_dependencies(self, dependencies):
        """Load dependencies into shopping cart UI.
        
        Args:
            dependencies (list[dict]): List containing dictionaries of dependent asset data.

        """
        for asset in dependencies:
            asset_parents = asset['parents']
            parent_item = None
            index = 0
            while index < len(asset_parents):
                parent_item = self.add_entity(asset_parents[index], parent_item)
                index += 1
            
            asset_type_item = self.add_asset_type(asset['type'], parent_item)
            self.add_asset(asset['name'], asset['id'], asset['versions'], asset_type_item)

        self.organize_content()
    
    def rename_entity(self, old_name, new_name):
        """Set new name for entities in asset_viewer.
        
        Args:
            old_name (str): Old name to find in asset_viewer.
            new_name (str): New name for matching items.

        """
        matches = self.asset_viewer.findItems(old_name, QtCore.Qt.MatchFixedString|QtCore.Qt.MatchRecursive, 1)
        for item in matches:
            display_widget = self.get_display_widget(item)
            if not display_widget:
                continue
            display_widget.set_data_text(new_name)

    def select_all(self):
        """Clear cart."""
        self.clear_assets()

    def add_asset(self, asset_name, asset_id, versions, asset_type_item):
        """Add asset data to asset_viewer. Create a new item for each version instead of consolidating them.
        
        Args:
            asset_name (str): Name of asset.
            asset_id (str): Id of asset in ftrack.
            versions (list[tuple]): List of tuples containing version data (version_number, version_id).
            asset_type_item (QtWidgets.QTreeWidgetItem): Parent item in asset_viewer containing data about asset type.

        """
        for index in range(asset_type_item.childCount()):
            item = asset_type_item.child(index)
            display_widget = self.get_display_widget(item)
            if display_widget.get_name() == asset_name and display_widget.get_selected_version() == versions[0]:
                return

        item = self.create_item(asset_name)
        asset_type_item.addChild(item)
        self.create_asset_display(item, asset_name, asset_id, versions)

    def on_entity_selected(self):
        """Remove content associated with entity."""
        self._remove_content(self.sender())

    def on_asset_type_selected(self):
        """Remove content associated with asset type."""
        self._remove_content(self.sender())

    def _remove_content(self, display_widget):
        """Remove content associated with display widget.
        
        Args:
            display_widget (asset_display_widgets.EntityDisplay): Selected display widget.

        """
        item = self.asset_viewer.itemAt(display_widget.pos())
        self.remove_children(item)

    def on_version_selected(self):
        """Remove selected version."""
        sender = self.sender()
        asset_item = self.asset_viewer.itemAt(sender.pos())
        self.remove_item(asset_item, asset_item.parent())

    def remove_children(self, item):
        """Remove children of selected item.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Selected item.
            
        """
        index = item.childCount() - 1
        while index > -1:
            child_item = item.child(index)
            self.remove_item(child_item, item)
            index -= 1

    def remove_item(self, item, parent_item=None):
        """Remove item and recursively remove its parent items if it was the only child item.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Selected item.
            parent_item (QtWidgets.QTreeWidgetItem, optional): Parent item in tree.

        """
        self.remove_display_widget(item)

        if not parent_item:
            index = self.asset_viewer.indexOfTopLevelItem(item)
            self.asset_viewer.takeTopLevelItem(index)
            return

        parent_item.removeChild(item)

        if not parent_item.childCount():
            grandparent_item = parent_item.parent()
            self.remove_item(parent_item, grandparent_item)

    def remove_display_widget(self, item):
        """Remove display widget associated with selected item.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Selected item.
            
        """
        self.asset_viewer.removeItemWidget(item, 0)

    def confirm_cart(self):
        """Collect current assets in cart and emit assets_selected signal with data necessary for copying."""
        iterator = QtWidgets.QTreeWidgetItemIterator(
            self.asset_viewer,
            flags=QtWidgets.QTreeWidgetItemIterator.NotHidden|QtWidgets.QTreeWidgetItemIterator.NoChildren
        )

        sequences = set()
        shots = set()
        assets = {}
        replacements = {}
        src_projects = set()

        while iterator.value():
            asset_item = iterator.value()
            
            asset_type_item = asset_item.parent()

            shot_item = asset_type_item.parent()

            sequence_item = shot_item.parent()
            src_seq_name, dest_seq_name = self.get_entity_names(sequence_item)
            sequences.add(dest_seq_name)

            src_shot_name, dest_shot_name = self.get_entity_names(shot_item)
            shot_data = (dest_shot_name, dest_seq_name)
            shots.add(shot_data)

            for src_name, dest_name in ((src_seq_name, dest_seq_name), (src_shot_name, dest_shot_name)):
                if src_name != dest_name:
                    replacements[src_name] = dest_name

            project_item = sequence_item.parent()
            src_project_name = project_item.text(1)
            src_projects.add(src_project_name)
            
            src_asset_name = asset_item.text(1)
            asset_name = src_asset_name.replace(src_shot_name, dest_shot_name, 1)
            asset_display = self.get_display_widget(asset_item)
            asset_id = asset_display.get_asset_id()
            version = asset_display.get_selected_version()

            asset_data = assets.get(asset_id)
            if not asset_data:
                asset_data = {
                    'name': asset_name,
                    'type': asset_type_item.text(1),
                    'parents': shot_data,
                    'versions': [version],
                    'src_project': src_project_name,
                    'src_asset': src_asset_name
                }
                
                assets[asset_id] = asset_data
            else:
                assets[asset_id]['versions'].append(version)

            iterator += 1

        data = {
            'sequences': list(sequences),
            'shots': list(shots),
            'assets': list(assets.values()),
            'replacements': replacements,
            'src_projects': list(src_projects)
        }

        self.assets_selected.emit(data)

    def get_entity_names(self, item):
        """Get entity names for a given item.
        
        Args:
            item (QtWidgets.QTreeWidgetItem): Item associated with entity.

        Returns:
            tuple: Tuple of old name and new name for entity.

        """
        display_widget = self.get_display_widget(item)
        if not display_widget:
            return item.text(1), item.text(1)
        
        dest_name = display_widget.get_data_text() or display_widget.get_name()
        return display_widget.get_name(), dest_name
    